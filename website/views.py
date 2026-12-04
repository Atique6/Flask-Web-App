from datetime import date, datetime
from flask import Blueprint, render_template, request, flash, redirect, url_for, abort
from flask_login import current_user, login_required
from sqlalchemy import or_
from sqlalchemy.orm import joinedload, selectinload
from sqlalchemy.exc import IntegrityError

from . import db
from .models import (
    Person, Customer, Buyer, Seller, RealEstateAgent,
    Property, Land, Residential, Commercial, OtherProperty,
    SubProperty, Utility, Development, Own,
    AgentFor, Offer, Buy, Sell, Purchase, Handling,
)


views = Blueprint('views', __name__)
PROPERTY_PAGE_SIZE = 12
LIST_PAGE_SIZE = 10


def paginate_query(query, per_page=LIST_PAGE_SIZE):
    return query.paginate(
        page=request.args.get('page', 1, type=int),
        per_page=per_page,
        error_out=False,
    )


def get_offer_or_404(property_id, offer_number):
    offer = db.session.get(Offer, (offer_number, property_id))
    if not offer:
        abort(404)
    return offer


def get_purchase_or_404(sale_date, property_id):
    purchase = db.session.get(Purchase, (sale_date, property_id))
    if not purchase:
        abort(404)
    return purchase


def realtor_required():
    if not current_user.is_authenticated or not current_user.is_realtor():
        abort(403)


def current_agent_profile():
    return current_user.realtor_profile if current_user.is_authenticated else None


def owned_property_ids(person_id):
    return [row.property_id for row in Own.query.filter_by(person_id=person_id).all()]


def can_manage_property(prop):
    if not current_user.is_authenticated:
        return False
    if current_user.is_realtor():
        return True
    return Own.query.filter_by(person_id=current_user.person_id, property_id=prop.property_id).first() is not None


def agent_client_ids(agent):
    if not agent:
        return []
    return [
        row.customer_id
        for row in AgentFor.query.filter_by(
            agent_id=agent.person_id,
            license_number=agent.license_number,
        ).all()
    ]


def offer_buyer_ids(offer):
    return [row.buyer_id for row in offer.buy_links]


def offer_seller_ids(offer):
    return [row.seller_id for row in offer.sell_links]


def realtor_offer_relevant(offer, agent):
    client_ids = set(agent_client_ids(agent))
    participant_ids = set(offer_buyer_ids(offer) + offer_seller_ids(offer))
    return bool(client_ids & participant_ids)


def can_edit_offer(offer):
    if not current_user.is_authenticated or not offer.is_active:
        return False
    if current_user.is_realtor():
        return realtor_offer_relevant(offer, current_agent_profile())
    return current_user.person_id in offer_buyer_ids(offer)


def can_decide_offer(offer):
    if not current_user.is_authenticated or not offer.is_active:
        return False
    sellers = set(offer_seller_ids(offer))
    if current_user.is_customer() and current_user.person_id in sellers:
        return True
    if current_user.is_realtor():
        client_ids = set(agent_client_ids(current_agent_profile()))
        return bool(client_ids & sellers)
    return False


def parse_int(value, default=None):
    value = (value or '').strip()
    if not value:
        return default
    try:
        return int(value)
    except ValueError:
        return default


def sync_property_types(prop, selected_types, form):
    selected = set(selected_types)

    if 'Land' in selected:
        if not prop.land:
            prop.land = Land()
        prop.land.ground_quality = form.get('ground_quality', '').strip()
    elif prop.land:
        db.session.delete(prop.land)

    if 'Residential' in selected:
        if not prop.residential:
            prop.residential = Residential()
        prop.residential.floor_plan = form.get('floor_plan', '').strip()
        prop.residential.number_rooms = parse_int(form.get('number_rooms'))
        prop.residential.house_number = parse_int(form.get('house_number'))
    elif prop.residential:
        db.session.delete(prop.residential)

    if 'Commercial' in selected:
        if not prop.commercial:
            prop.commercial = Commercial()
        prop.commercial.power_capacity = form.get('power_capacity', '').strip()
    elif prop.commercial:
        db.session.delete(prop.commercial)

    if 'Other' in selected:
        if not prop.other_type:
            prop.other_type = OtherProperty()
    elif prop.other_type:
        db.session.delete(prop.other_type)


def sync_property_lists(prop, form):
    Utility.query.filter_by(property_id=prop.property_id).delete(synchronize_session=False)
    for name in form.get('utilities', '').split(','):
        name = name.strip()
        if name:
            db.session.add(Utility(property_id=prop.property_id, utilities=name))

    Development.query.filter_by(property_id=prop.property_id).delete(synchronize_session=False)
    for name in form.get('developments', '').split(','):
        name = name.strip()
        if name:
            db.session.add(Development(property_id=prop.property_id, small_development=name))


def sync_property_parents(prop, parent_ids):
    SubProperty.query.filter_by(property_id=prop.property_id).delete(synchronize_session=False)
    for raw_id in parent_ids:
        parent_id = parse_int(raw_id)
        if parent_id and parent_id != prop.property_id and db.session.get(Property, parent_id):
            db.session.add(SubProperty(super_property_id=parent_id, property_id=prop.property_id))


def sync_property_owners(prop, owner_ids):
    Own.query.filter_by(property_id=prop.property_id).delete(synchronize_session=False)
    for raw_id in owner_ids:
        person_id = parse_int(raw_id)
        person = db.session.get(Person, person_id) if person_id else None
        if person:
            db.session.add(Own(person_id=person_id, property_id=prop.property_id))


def property_form_context(prop=None):
    people = Person.query.order_by(Person.first_name, Person.last_name).all()
    parent_options = Property.query.order_by(Property.title).all()
    return dict(property=prop, people=people, parent_options=parent_options)


@views.route('/')
def home():
    featured = Property.query.filter_by(reviewed=True).order_by(Property.property_id.desc()).limit(3).all()
    return render_template('home.html', user=current_user, featured_properties=featured)


@views.route('/properties')
def properties():
    query = Property.query

    location = request.args.get('location', '').strip()
    property_type = request.args.get('type', '').strip()
    max_price = request.args.get('max_price', '').strip()
    min_sqft = request.args.get('min_sqft', '').strip()
    year_built = request.args.get('year_built', '').strip()
    reviewed = request.args.get('reviewed', '').strip()
    sort = request.args.get('sort', 'newest')

    if location:
        needle = f'%{location}%'
        query = query.filter(or_(Property.city.ilike(needle), Property.address.ilike(needle)))

    if property_type == 'Residential':
        query = query.filter(Property.residential.has())
    elif property_type == 'Commercial':
        query = query.filter(Property.commercial.has())
    elif property_type == 'Land':
        query = query.filter(Property.land.has())
    elif property_type == 'Other':
        query = query.filter(Property.other_type.has())

    if max_price.isdigit():
        query = query.filter(Property.current_price <= int(max_price))
    if min_sqft.isdigit():
        query = query.filter(Property.square_footage >= int(min_sqft))
    if year_built.isdigit():
        query = query.filter(Property.year_built >= int(year_built))
    if reviewed == 'yes':
        query = query.filter(Property.reviewed.is_(True))
    elif reviewed == 'no':
        query = query.filter(Property.reviewed.is_(False))

    if sort == 'price_low':
        query = query.order_by(Property.current_price.asc())
    elif sort == 'price_high':
        query = query.order_by(Property.current_price.desc())
    elif sort == 'size':
        query = query.order_by(Property.square_footage.desc())
    elif sort == 'year':
        query = query.order_by(Property.year_built.desc())
    else:
        query = query.order_by(Property.property_id.desc())

    properties = paginate_query(query, PROPERTY_PAGE_SIZE)
    return render_template('properties.html', user=current_user, properties=properties)


@views.route('/property/<int:property_id>')
def property_detail(property_id):
    prop = db.get_or_404(Property, property_id)
    history = Purchase.query.filter_by(property_id=property_id).order_by(Purchase.sale_date.desc()).all()
    active_offers = Offer.query.filter_by(property_id=property_id, is_active=True).order_by(Offer.created_at.desc()).all()
    return render_template(
        'property_detail.html', user=current_user, property=prop,
        history=history, active_offers=active_offers,
    )


@views.route('/dashboard')
@login_required
def dashboard():
    if current_user.is_realtor():
        agent = current_agent_profile()
        client_count = AgentFor.query.filter_by(agent_id=agent.person_id, license_number=agent.license_number).count()
        pending_count = Property.query.filter_by(reviewed=False).count()
        client_ids = agent_client_ids(agent)
        if client_ids:
            offer_count = Offer.query.filter(
                Offer.is_active.is_(True),
                or_(
                    Offer.buy_links.any(Buy.buyer_id.in_(client_ids)),
                    Offer.sell_links.any(Sell.seller_id.in_(client_ids)),
                ),
            ).count()
        else:
            offer_count = 0
        handled = Handling.query.filter_by(agent_id=agent.person_id, license_number=agent.license_number).count()
        return render_template(
            'dashboard_realtor.html', user=current_user,
            client_count=client_count, pending_count=pending_count,
            offer_count=offer_count, purchase_count=handled,
        )

    person_id = current_user.person_id
    my_properties = Own.query.filter_by(person_id=person_id).count()
    my_offers = Offer.query.filter(
        or_(
            Offer.buy_links.any(Buy.buyer_id == person_id),
            Offer.sell_links.any(Sell.seller_id == person_id),
        )
    ).count()
    my_purchases = Purchase.query.filter(
        Purchase.offer.has(
            or_(
                Offer.buy_links.any(Buy.buyer_id == person_id),
                Offer.sell_links.any(Sell.seller_id == person_id),
            )
        )
    ).count()
    agent_count = AgentFor.query.filter_by(customer_id=person_id).count()
    return render_template(
        'dashboard_customer.html', user=current_user,
        my_properties=my_properties, my_offers=my_offers,
        my_purchases=my_purchases, agent_count=agent_count,
    )


@views.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.first_name = request.form.get('first_name', '').strip()
        current_user.last_name = request.form.get('last_name', '').strip()
        current_user.phone_number = request.form.get('phone_number', '').strip()

        if current_user.is_customer():
            roles = set(request.form.getlist('customer_roles'))
            if not roles & {'buyer', 'seller'}:
                flash('A customer must remain a buyer, seller, or both.', 'error')
                return redirect(url_for('views.profile'))

            if 'buyer' in roles:
                if not current_user.buyer:
                    current_user.buyer = Buyer()
                current_user.buyer.preferred_property = request.form.get('preferred_property', '').strip()
            elif current_user.buyer:
                buyer_used = Buy.query.filter_by(buyer_id=current_user.person_id).first() or Purchase.query.filter_by(buyer_id=current_user.person_id).first()
                if buyer_used:
                    flash('You cannot remove the Buyer role because it is part of offer or purchase history.', 'error')
                    return redirect(url_for('views.profile'))
                db.session.delete(current_user.buyer)

            if 'seller' in roles:
                if not current_user.seller:
                    current_user.seller = Seller()
                current_user.seller.preferred_communication = request.form.get('preferred_communication', 'Email').strip()
            elif current_user.seller:
                seller_used = Sell.query.filter_by(seller_id=current_user.person_id).first() or Purchase.query.filter_by(seller_id=current_user.person_id).first()
                if seller_used:
                    flash('You cannot remove the Seller role because it is part of offer or purchase history.', 'error')
                    return redirect(url_for('views.profile'))
                db.session.delete(current_user.seller)

        elif current_user.is_realtor():
            current_user.realtor_profile.agency = request.form.get('agency', '').strip()

        db.session.commit()
        flash('Profile updated.', 'success')
        return redirect(url_for('views.profile'))

    return render_template('profile.html', user=current_user)


@views.route('/account/delete', methods=['POST'])
@login_required
def delete_account():
    # Historical purchases restrict deletion, matching the documented RESTRICT behavior.
    if Purchase.query.filter(or_(Purchase.buyer_id == current_user.person_id, Purchase.seller_id == current_user.person_id)).first():
        flash('This account cannot be deleted because it is part of purchase history.', 'error')
        return redirect(url_for('views.profile'))

    person = db.session.get(Person, current_user.person_id)
    db.session.delete(person)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash('This account is still referenced by other database records.', 'error')
        return redirect(url_for('views.profile'))

    return redirect(url_for('views.home'))


@views.route('/property/add', methods=['GET', 'POST'])
@login_required
def add_property():
    context = property_form_context()

    if request.method == 'POST':
        selected_types = request.form.getlist('property_types')
        if not selected_types:
            flash('A property must belong to at least one property type.', 'error')
            return render_template('property_form.html', user=current_user, **context)

        if current_user.is_realtor():
            owner_ids = request.form.getlist('owner_ids')
            valid_owner_ids = [x for x in owner_ids if parse_int(x) and db.session.get(Person, parse_int(x))]
            if not valid_owner_ids:
                flash('A property must have at least one owner.', 'error')
                return render_template('property_form.html', user=current_user, **context)
        else:
            owner_ids = [str(current_user.person_id)]

        prop = Property(
            title=request.form.get('title', '').strip(),
            description=request.form.get('description', '').strip(),
            square_footage=parse_int(request.form.get('square_footage'), 0),
            year_built=parse_int(request.form.get('year_built')),
            inspection_report=request.form.get('inspection_report', '').strip() or 'Not yet provided',
            address=request.form.get('address', '').strip(),
            city=request.form.get('city', 'Calgary').strip(),
            province=request.form.get('province', 'AB').strip(),
            current_price=parse_int(request.form.get('current_price'), 0),
            reviewed=current_user.is_realtor(),
            image_filename=request.form.get('image_filename', 'property1.jpg').strip() or 'property1.jpg',
        )
        db.session.add(prop)
        db.session.flush()

        sync_property_types(prop, selected_types, request.form)
        sync_property_lists(prop, request.form)
        sync_property_owners(prop, owner_ids)
        sync_property_parents(prop, request.form.getlist('parent_ids'))

        db.session.commit()
        flash('Property added.' + (' It is pending realtor review.' if not prop.reviewed else ''), 'success')
        return redirect(url_for('views.property_detail', property_id=prop.property_id))

    return render_template('property_form.html', user=current_user, **context)


@views.route('/property/<int:property_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_property(property_id):
    prop = db.get_or_404(Property, property_id)
    if not can_manage_property(prop):
        abort(403)

    context = property_form_context(prop)

    if request.method == 'POST':
        selected_types = request.form.getlist('property_types')
        if not selected_types:
            flash('A property must belong to at least one property type.', 'error')
            return render_template('property_form.html', user=current_user, **context)

        prop.title = request.form.get('title', '').strip()
        prop.description = request.form.get('description', '').strip()
        prop.square_footage = parse_int(request.form.get('square_footage'), 0)
        prop.year_built = parse_int(request.form.get('year_built'))
        prop.inspection_report = request.form.get('inspection_report', '').strip() or 'Not yet provided'
        prop.address = request.form.get('address', '').strip()
        prop.city = request.form.get('city', '').strip()
        prop.province = request.form.get('province', '').strip()
        prop.current_price = parse_int(request.form.get('current_price'), 0)
        prop.image_filename = request.form.get('image_filename', prop.image_filename).strip() or prop.image_filename

        if current_user.is_realtor():
            owner_ids = request.form.getlist('owner_ids')
            valid_owner_ids = [x for x in owner_ids if parse_int(x) and db.session.get(Person, parse_int(x))]
            if not valid_owner_ids:
                flash('A property must have at least one owner.', 'error')
                return render_template('property_form.html', user=current_user, **context)
            sync_property_owners(prop, valid_owner_ids)
            prop.reviewed = True
        else:
            prop.reviewed = False

        sync_property_types(prop, selected_types, request.form)
        sync_property_lists(prop, request.form)
        sync_property_parents(prop, request.form.getlist('parent_ids'))

        db.session.commit()
        flash('Property updated.' + (' Changes are pending review.' if not prop.reviewed else ''), 'success')
        return redirect(url_for('views.property_detail', property_id=prop.property_id))

    return render_template('property_form.html', user=current_user, **context)


@views.route('/property/<int:property_id>/delete', methods=['POST'])
@login_required
def delete_property(property_id):
    prop = db.get_or_404(Property, property_id)
    if not can_manage_property(prop):
        abort(403)
    if prop.purchases:
        flash('A property with purchase history cannot be deleted.', 'error')
        return redirect(url_for('views.property_detail', property_id=property_id))
    db.session.delete(prop)
    db.session.commit()
    flash('Property deleted.', 'success')
    return redirect(url_for('views.properties'))


@views.route('/property/<int:property_id>/review', methods=['POST'])
@login_required
def review_property(property_id):
    realtor_required()
    prop = db.get_or_404(Property, property_id)
    prop.reviewed = True
    db.session.commit()
    flash('Property marked as reviewed.', 'success')
    return redirect(url_for('views.property_detail', property_id=property_id))


@views.route('/property/<int:property_id>/offer', methods=['GET', 'POST'])
@login_required
def make_offer(property_id):
    prop = db.get_or_404(Property, property_id)
    seller_ids = [owner.person_id for owner in prop.ownership_links if owner.person.is_seller()]
    if not seller_ids:
        flash('This property does not currently have a seller who can participate in an offer.', 'error')
        return redirect(url_for('views.property_detail', property_id=property_id))

    buyer_people = []
    if current_user.is_realtor():
        agent = current_agent_profile()
        clients = agent_client_ids(agent)
        buyer_people = (
            Person.query.join(Buyer, Buyer.person_id == Person.person_id)
            .filter(Person.person_id.in_(clients)).order_by(Person.first_name).all()
        ) if clients else []
        if not buyer_people:
            flash('Add at least one Buyer client before making an offer on a client\'s behalf.', 'error')
            return redirect(url_for('views.clients'))
    elif not current_user.is_buyer():
        flash('Only customers with the Buyer role can make an offer.', 'error')
        return redirect(url_for('views.profile'))
    elif current_user.person_id in seller_ids:
        flash('You cannot make a buyer offer on a property you own.', 'error')
        return redirect(url_for('views.property_detail', property_id=property_id))

    if request.method == 'POST':
        if current_user.is_realtor():
            requested = {parse_int(x) for x in request.form.getlist('buyer_ids')}
            valid = {p.person_id for p in buyer_people}
            buyer_ids = sorted(x for x in requested if x in valid and x not in seller_ids)
            if not buyer_ids:
                flash('Select at least one Buyer client.', 'error')
                return render_template('offer_form.html', user=current_user, property=prop, buyer_people=buyer_people)
        else:
            buyer_ids = [current_user.person_id]

        max_number = db.session.query(db.func.max(Offer.offer_number)).filter_by(property_id=property_id).scalar() or 0
        deadline_text = request.form.get('deadline', '').strip()
        deadline = datetime.strptime(deadline_text, '%Y-%m-%d').date() if deadline_text else None

        offer = Offer(
            offer_number=max_number + 1,
            property_id=property_id,
            asking_price=parse_int(request.form.get('amount'), prop.current_price),
            contract=request.form.get('contract', '').strip() or 'Standard purchase offer',
            deadline=deadline,
            is_active=True,
            status='Pending',
        )
        db.session.add(offer)
        db.session.flush()

        for buyer_id in buyer_ids:
            db.session.add(Buy(offer_number=offer.offer_number, property_id=property_id, buyer_id=buyer_id))
        for seller_id in seller_ids:
            db.session.add(Sell(offer_number=offer.offer_number, property_id=property_id, seller_id=seller_id))

        db.session.commit()
        flash('Offer submitted.', 'success')
        return redirect(url_for('views.offers'))

    return render_template('offer_form.html', user=current_user, property=prop, buyer_people=buyer_people)


@views.route('/offer/<int:property_id>/<int:offer_number>/edit', methods=['GET', 'POST'])
@login_required
def edit_offer(property_id, offer_number):
    offer = get_offer_or_404(property_id, offer_number)
    if not can_edit_offer(offer):
        abort(403)

    if request.method == 'POST':
        offer.asking_price = parse_int(request.form.get('amount'), offer.asking_price)
        offer.contract = request.form.get('contract', '').strip() or offer.contract
        deadline_text = request.form.get('deadline', '').strip()
        offer.deadline = datetime.strptime(deadline_text, '%Y-%m-%d').date() if deadline_text else None
        db.session.commit()
        flash('Offer updated.', 'success')
        return redirect(url_for('views.offers'))

    return render_template('offer_edit.html', user=current_user, offer=offer)


@views.route('/offers')
@login_required
def offers():
    if current_user.is_realtor():
        agent = current_agent_profile()
        client_ids = agent_client_ids(agent)
        query = Offer.query.filter(
            or_(
                Offer.buy_links.any(Buy.buyer_id.in_(client_ids)),
                Offer.sell_links.any(Sell.seller_id.in_(client_ids)),
            )
        ) if client_ids else Offer.query.filter(False)
    else:
        person_id = current_user.person_id
        query = Offer.query.filter(
            or_(
                Offer.buy_links.any(Buy.buyer_id == person_id),
                Offer.sell_links.any(Sell.seller_id == person_id),
            )
        )
    query = query.options(
        joinedload(Offer.property),
        selectinload(Offer.buy_links).joinedload(Buy.buyer).joinedload(Buyer.person),
        selectinload(Offer.sell_links).joinedload(Sell.seller).joinedload(Seller.person),
    )
    offers_page = paginate_query(query.order_by(Offer.created_at.desc(), Offer.offer_number.desc()))
    return render_template('offers.html', user=current_user, offers=offers_page)


@views.route('/offer/<int:property_id>/<int:offer_number>/<action>', methods=['POST'])
@login_required
def offer_action(property_id, offer_number, action):
    offer = get_offer_or_404(property_id, offer_number)
    if not can_decide_offer(offer):
        abort(403)
    if not offer.is_active:
        flash('This offer is already closed.', 'error')
        return redirect(url_for('views.offers'))

    if action == 'reject':
        offer.status = 'Rejected'
        offer.is_active = False
        db.session.commit()
        flash('Offer rejected.', 'success')
        return redirect(url_for('views.offers'))

    if action != 'accept':
        abort(404)

    buyers = offer_buyer_ids(offer)
    sellers = offer_seller_ids(offer)
    if not buyers or not sellers:
        flash('An offer must have at least one buyer and seller before it can be accepted.', 'error')
        return redirect(url_for('views.offers'))

    today = date.today()
    if db.session.get(Purchase, (today, property_id)):
        flash('A purchase for this property has already been recorded today.', 'error')
        return redirect(url_for('views.offers'))

    offer.status = 'Accepted'
    offer.is_active = False
    for other in offer.property.offers:
        if other.offer_number != offer.offer_number and other.is_active:
            other.is_active = False
            other.status = 'Closed'

    purchase = Purchase(
        sale_date=today,
        property_id=property_id,
        offer_number=offer.offer_number,
        closing_price=offer.asking_price,
        seller_id=sellers[0],
        buyer_id=buyers[0],
    )
    db.session.add(purchase)
    db.session.flush()

    # Transfer ownership to every buyer on the accepted offer.
    Own.query.filter_by(property_id=property_id).delete(synchronize_session=False)
    for buyer_id in buyers:
        db.session.add(Own(person_id=buyer_id, property_id=property_id))

    # Every agent representing a buyer or seller becomes a handling agent.
    participant_ids = set(buyers + sellers)
    links = AgentFor.query.filter(AgentFor.customer_id.in_(participant_ids)).all()
    seen = set()
    for link in links:
        key = (link.agent_id, link.license_number)
        if key not in seen:
            db.session.add(Handling(
                agent_id=link.agent_id,
                license_number=link.license_number,
                sale_date=today,
                property_id=property_id,
            ))
            seen.add(key)

    db.session.commit()
    flash('Offer accepted, purchase recorded, and ownership transferred.', 'success')
    return redirect(url_for('views.offers'))


@views.route('/purchases')
@login_required
def purchases():
    if current_user.is_realtor():
        agent = current_agent_profile()
        query = Purchase.query.join(
            Handling,
            (Handling.sale_date == Purchase.sale_date)
            & (Handling.property_id == Purchase.property_id),
        ).filter_by(agent_id=agent.person_id, license_number=agent.license_number)
    else:
        person_id = current_user.person_id
        query = Purchase.query.filter(
            Purchase.offer.has(
                or_(
                    Offer.buy_links.any(Buy.buyer_id == person_id),
                    Offer.sell_links.any(Sell.seller_id == person_id),
                )
            )
        )
    query = query.options(
        joinedload(Purchase.property),
        joinedload(Purchase.buyer).joinedload(Buyer.person),
        joinedload(Purchase.seller).joinedload(Seller.person),
        selectinload(Purchase.handling_links)
        .joinedload(Handling.agent)
        .joinedload(RealEstateAgent.person),
    )
    purchases_page = paginate_query(
        query.order_by(Purchase.sale_date.desc(), Purchase.property_id.desc())
    )
    return render_template('purchases.html', user=current_user, purchases=purchases_page)


@views.route('/agents')
@login_required
def agents():
    agents_query = RealEstateAgent.query.join(
        Person, Person.person_id == RealEstateAgent.person_id
    ).order_by(Person.first_name, Person.last_name, RealEstateAgent.license_number)
    agents_page = paginate_query(agents_query)
    my_links = set()
    if current_user.is_customer():
        my_links = {
            (x.agent_id, x.license_number)
            for x in AgentFor.query.filter_by(customer_id=current_user.person_id).all()
        }
    return render_template('agents.html', user=current_user, agents=agents_page, my_links=my_links)


@views.route('/agent/<int:agent_id>/<license_number>/toggle', methods=['POST'])
@login_required
def toggle_agent(agent_id, license_number):
    if not current_user.is_customer():
        abort(403)
    agent = db.session.get(RealEstateAgent, (license_number, agent_id))
    if not agent:
        abort(404)

    link = AgentFor.query.filter_by(
        agent_id=agent_id,
        license_number=license_number,
        customer_id=current_user.person_id,
    ).first()
    if link:
        db.session.delete(link)
        flash('Real estate agent removed.', 'success')
    else:
        db.session.add(AgentFor(
            agent_id=agent_id,
            license_number=license_number,
            customer_id=current_user.person_id,
        ))
        flash('Real estate agent added.', 'success')
    db.session.commit()
    return redirect(url_for('views.agents'))


@views.route('/clients')
@login_required
def clients():
    realtor_required()
    agent = current_agent_profile()
    clients_query = Person.query.join(
        Customer, Customer.person_id == Person.person_id
    ).join(
        AgentFor, AgentFor.customer_id == Customer.person_id
    ).filter(
        AgentFor.agent_id == agent.person_id,
        AgentFor.license_number == agent.license_number,
    ).order_by(Person.first_name, Person.last_name)
    clients_page = paginate_query(clients_query)
    available = Person.query.join(Customer, Customer.person_id == Person.person_id).order_by(Person.first_name).all()
    return render_template('clients.html', user=current_user, clients=clients_page, available=available)


@views.route('/clients/add', methods=['POST'])
@login_required
def add_client():
    realtor_required()
    agent = current_agent_profile()
    customer_id = parse_int(request.form.get('customer_id'))
    customer = db.session.get(Customer, customer_id) if customer_id else None
    if not customer:
        abort(400)

    exists = AgentFor.query.filter_by(
        agent_id=agent.person_id,
        license_number=agent.license_number,
        customer_id=customer_id,
    ).first()
    if not exists:
        db.session.add(AgentFor(
            agent_id=agent.person_id,
            license_number=agent.license_number,
            customer_id=customer_id,
        ))
        db.session.commit()
        flash('Client added.', 'success')
    return redirect(url_for('views.clients'))


@views.route('/clients/<int:customer_id>/remove', methods=['POST'])
@login_required
def remove_client(customer_id):
    realtor_required()
    agent = current_agent_profile()
    link = AgentFor.query.filter_by(
        agent_id=agent.person_id,
        license_number=agent.license_number,
        customer_id=customer_id,
    ).first_or_404()
    db.session.delete(link)
    db.session.commit()
    flash('Client removed.', 'success')
    return redirect(url_for('views.clients'))


@views.route('/review-queue')
@login_required
def review_queue():
    realtor_required()
    query = Property.query.filter_by(reviewed=False).order_by(Property.property_id.desc())
    properties_page = paginate_query(query, PROPERTY_PAGE_SIZE)
    return render_template('review_queue.html', user=current_user, properties=properties_page)
