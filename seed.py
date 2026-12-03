from datetime import date, timedelta
from werkzeug.security import generate_password_hash

from website import create_app, db
from website.models import (
    Person, Customer, Buyer, Seller, RealEstateAgent,
    Property, Land, Residential, Commercial, OtherProperty,
    Utility, Development, Own, SubProperty, AgentFor,
    Offer, Buy, Sell, Purchase, Handling,
)


app = create_app()


def add_customer(email, first, last, *, buyer=False, seller=False,
                 preferred_property='', communication='Email', phone=''):
    person = Person(
        email=email,
        password=PASSWORD,
        first_name=first,
        last_name=last,
        phone_number=phone,
    )
    db.session.add(person)
    db.session.flush()
    db.session.add(Customer(person_id=person.person_id))
    if buyer:
        db.session.add(Buyer(person_id=person.person_id, preferred_property=preferred_property))
    if seller:
        db.session.add(Seller(person_id=person.person_id, preferred_communication=communication))
    return person


def add_realtor(email, first, last, license_number, agency, phone=''):
    person = Person(
        email=email,
        password=PASSWORD,
        first_name=first,
        last_name=last,
        phone_number=phone,
    )
    db.session.add(person)
    db.session.flush()
    profile = RealEstateAgent(
        license_number=license_number,
        person_id=person.person_id,
        agency=agency,
    )
    db.session.add(profile)
    return person, profile


def add_property(title, address, price, sqft, image, description='', city='Calgary',
                 province='AB', year=None, reviewed=True, inspection='Passed'):
    prop = Property(
        title=title,
        description=description,
        square_footage=sqft,
        year_built=year,
        inspection_report=inspection,
        address=address,
        city=city,
        province=province,
        current_price=price,
        reviewed=reviewed,
        image_filename=image,
    )
    db.session.add(prop)
    db.session.flush()
    return prop


with app.app_context():
    db.drop_all()
    db.create_all()

    PASSWORD = generate_password_hash('password123', method='scrypt')

    amina = add_customer('customer@homegrid.ca', 'Amina', 'Khan', buyer=True,
                         preferred_property='Residential', phone='403-555-0101')
    daniel = add_customer('seller@homegrid.ca', 'Daniel', 'Lee', seller=True,
                          communication='Phone', phone='403-555-0102')
    sara = add_customer('both@homegrid.ca', 'Sara', 'Ahmed', buyer=True, seller=True,
                        preferred_property='Residential / Commercial', communication='Email', phone='403-555-0104')

    maya, maya_agent = add_realtor('realtor@homegrid.ca', 'Maya', 'Patel', 'AB-47133', 'HomeGrid Realty', '403-555-0103')
    owen, owen_agent = add_realtor('realtor2@homegrid.ca', 'Owen', 'Martin', 'AB-47144', 'Prairie Key Realty')

    # Customer-agent N:M relationships.
    db.session.add_all([
        AgentFor(agent_id=maya.person_id, license_number=maya_agent.license_number, customer_id=amina.person_id),
        AgentFor(agent_id=maya.person_id, license_number=maya_agent.license_number, customer_id=sara.person_id),
        AgentFor(agent_id=owen.person_id, license_number=owen_agent.license_number, customer_id=daniel.person_id),
    ])

    p1 = add_property('Modern Family Home', '128 Aspen Ridge Way', 649900, 2150, 'property1.jpg',
                      'Bright family home with an open layout and attached garage.', year=2019)
    p1.residential = Residential(floor_plan='Open concept', number_rooms=8, house_number=128)
    db.session.add_all([
        Own(person_id=daniel.person_id, property_id=p1.property_id),
        Own(person_id=sara.person_id, property_id=p1.property_id),  # Multiple owners.
        Utility(property_id=p1.property_id, utilities='Electricity'),
        Utility(property_id=p1.property_id, utilities='Water'),
        Utility(property_id=p1.property_id, utilities='Natural Gas'),
        Development(property_id=p1.property_id, small_development='Finished basement'),
        Development(property_id=p1.property_id, small_development='Detached deck'),
    ])

    p2 = add_property('Contemporary Suburban Home', '42 Prairie Springs Drive', 529000, 1820, 'property2.jpg',
                      'Updated suburban property with convenient access to local services.', city='Airdrie', year=2017)
    p2.residential = Residential(floor_plan='Two storey', number_rooms=7, house_number=42)
    db.session.add_all([
        Own(person_id=amina.person_id, property_id=p2.property_id),
        Utility(property_id=p2.property_id, utilities='Electricity'),
        Utility(property_id=p2.property_id, utilities='Water'),
    ])

    p3 = add_property('Mixed-Use Building', '91 Westmount Crescent', 1195000, 5100, 'property3.jpg',
                      'Mixed-use property containing residential and commercial space.', year=2021)
    p3.residential = Residential(floor_plan='Upper residential units', number_rooms=12, house_number=91)
    p3.commercial = Commercial(power_capacity='400A three-phase')  # Overlapping property types.
    db.session.add_all([
        Own(person_id=daniel.person_id, property_id=p3.property_id),
        Utility(property_id=p3.property_id, utilities='Electricity'),
        Utility(property_id=p3.property_id, utilities='Water'),
        Utility(property_id=p3.property_id, utilities='Natural Gas'),
        Development(property_id=p3.property_id, small_development='Ground-floor retail'),
    ])

    p4 = add_property('Downtown Commercial Space', '305 8 Avenue SW', 875000, 2600, 'commercial.jpg',
                      'Flexible commercial space suitable for office or retail use.', year=2012)
    p4.commercial = Commercial(power_capacity='200A three-phase')
    db.session.add_all([
        Own(person_id=sara.person_id, property_id=p4.property_id),
        Utility(property_id=p4.property_id, utilities='Electricity'),
        Utility(property_id=p4.property_id, utilities='Commercial HVAC'),
    ])

    p5 = add_property('Development Land', 'Range Road 24', 430000, 9500, 'land.jpg',
                      'Land suitable for future development subject to approval.', city='Rocky View County', reviewed=False,
                      inspection='Land assessment pending')
    p5.land = Land(ground_quality='Good')
    p5.other_type = OtherProperty()  # Another overlapping classification.
    db.session.add_all([
        Own(person_id=sara.person_id, property_id=p5.property_id),
        Utility(property_id=p5.property_id, utilities='Electricity nearby'),
        Development(property_id=p5.property_id, small_development='Potential residential development'),
    ])

    p6 = add_property('Residential Unit 201', '91 Westmount Crescent Unit 201', 349000, 920, 'property4.jpg',
                      'Residential unit located inside the mixed-use building.', year=2021)
    p6.residential = Residential(floor_plan='Condo unit', number_rooms=4, house_number=201)
    db.session.add_all([
        Own(person_id=daniel.person_id, property_id=p6.property_id),
        Utility(property_id=p6.property_id, utilities='Electricity'),
        Utility(property_id=p6.property_id, utilities='Water'),
        SubProperty(super_property_id=p3.property_id, property_id=p6.property_id),
    ])

    # Historical accepted offer / purchase for p2.
    old_offer = Offer(
        offer_number=1,
        property_id=p2.property_id,
        is_active=False,
        contract='Accepted purchase offer',
        asking_price=510000,
        deadline=date.today() - timedelta(days=40),
        status='Accepted',
    )
    db.session.add(old_offer)
    db.session.flush()
    db.session.add_all([
        Buy(offer_number=1, property_id=p2.property_id, buyer_id=amina.person_id),
        Sell(offer_number=1, property_id=p2.property_id, seller_id=daniel.person_id),
    ])
    purchase_date = date.today() - timedelta(days=35)
    purchase = Purchase(
        sale_date=purchase_date,
        property_id=p2.property_id,
        offer_number=1,
        closing_price=510000,
        seller_id=daniel.person_id,
        buyer_id=amina.person_id,
    )
    db.session.add(purchase)
    db.session.flush()
    # Multiple agents handling the same purchase.
    db.session.add_all([
        Handling(agent_id=maya.person_id, license_number=maya_agent.license_number,
                 sale_date=purchase_date, property_id=p2.property_id),
        Handling(agent_id=owen.person_id, license_number=owen_agent.license_number,
                 sale_date=purchase_date, property_id=p2.property_id),
    ])

    # Active offer with multiple sellers.
    pending = Offer(
        offer_number=1,
        property_id=p1.property_id,
        is_active=True,
        contract='Standard purchase offer',
        asking_price=625000,
        deadline=date.today() + timedelta(days=7),
        status='Pending',
    )
    db.session.add(pending)
    db.session.flush()
    db.session.add(Buy(offer_number=1, property_id=p1.property_id, buyer_id=amina.person_id))
    db.session.add_all([
        Sell(offer_number=1, property_id=p1.property_id, seller_id=daniel.person_id),
        Sell(offer_number=1, property_id=p1.property_id, seller_id=sara.person_id),
    ])

    db.session.commit()

    print('HomeGrid SQLite demo database created.')
    print('Customer (Buyer): customer@homegrid.ca / password123')
    print('Customer (Seller): seller@homegrid.ca / password123')
    print('Customer (Buyer + Seller): both@homegrid.ca / password123')
    print('Realtor: realtor@homegrid.ca / password123')
    print('Second Realtor: realtor2@homegrid.ca / password123')
