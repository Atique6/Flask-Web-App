from datetime import date, datetime
from flask_login import UserMixin
from sqlalchemy import ForeignKeyConstraint
from . import db
import builtins


class Person(db.Model, UserMixin):
    __tablename__ = 'people'

    person_id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(255), nullable=False)
    last_name = db.Column(db.String(255), nullable=False, default='')
    email = db.Column(db.String(255), unique=True, nullable=False)
    phone_number = db.Column(db.String(255), default='')

    # Application-only field needed for authentication.
    password = db.Column(db.String(255), nullable=False)

    customer = db.relationship('Customer', back_populates='person', uselist=False, cascade='all, delete-orphan')
    buyer = db.relationship('Buyer', back_populates='person', uselist=False, cascade='all, delete-orphan')
    seller = db.relationship('Seller', back_populates='person', uselist=False, cascade='all, delete-orphan')
    realtor_profiles = db.relationship('RealEstateAgent', back_populates='person', cascade='all, delete-orphan')

    ownership_links = db.relationship('Own', back_populates='person', cascade='all, delete-orphan')

    @builtins.property
    def id(self):
        return self.person_id

    @builtins.property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'.strip()

    def is_customer(self):
        return self.customer is not None

    def is_realtor(self):
        return len(self.realtor_profiles) > 0

    def is_buyer(self):
        return self.buyer is not None

    def is_seller(self):
        return self.seller is not None

    @builtins.property
    def realtor_profile(self):
        return self.realtor_profiles[0] if self.realtor_profiles else None


class Customer(db.Model):
    __tablename__ = 'customer'
    person_id = db.Column(db.Integer, db.ForeignKey('people.person_id', ondelete='CASCADE'), primary_key=True)
    person = db.relationship('Person', back_populates='customer')


class Buyer(db.Model):
    __tablename__ = 'buyer'
    person_id = db.Column(db.Integer, db.ForeignKey('people.person_id', ondelete='CASCADE'), primary_key=True)
    preferred_property = db.Column(db.String(255), default='')
    person = db.relationship('Person', back_populates='buyer')
    buy_links = db.relationship('Buy', back_populates='buyer', cascade='all, delete-orphan')


class Seller(db.Model):
    __tablename__ = 'seller'
    person_id = db.Column(db.Integer, db.ForeignKey('people.person_id', ondelete='CASCADE'), primary_key=True)
    preferred_communication = db.Column(db.String(255), default='Email')
    person = db.relationship('Person', back_populates='seller')
    sell_links = db.relationship('Sell', back_populates='seller', cascade='all, delete-orphan')


class RealEstateAgent(db.Model):
    __tablename__ = 'realestateagent'

    license_number = db.Column(db.String(100), primary_key=True)
    person_id = db.Column(db.Integer, db.ForeignKey('people.person_id', ondelete='CASCADE'), primary_key=True)
    agency = db.Column(db.String(255), default='')

    person = db.relationship('Person', back_populates='realtor_profiles')
    client_links = db.relationship('AgentFor', back_populates='agent', cascade='all, delete-orphan')
    handling_links = db.relationship('Handling', back_populates='agent', cascade='all, delete-orphan')


class Property(db.Model):
    __tablename__ = 'property'

    property_id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(255), default='')
    square_footage = db.Column(db.Integer, nullable=False)
    year_built = db.Column(db.Integer, nullable=True)
    inspection_report = db.Column(db.String(255), default='Not yet provided')
    address = db.Column(db.String(255), nullable=False)
    reviewed = db.Column(db.Boolean, default=False, nullable=False)

    # Application presentation fields. They do not replace the documented schema fields.
    title = db.Column(db.String(150), nullable=False)
    city = db.Column(db.String(100), default='Calgary')
    province = db.Column(db.String(50), default='AB')
    current_price = db.Column(db.Integer, nullable=False, default=0)
    image_filename = db.Column(db.String(120), default='property1.jpg')

    land = db.relationship('Land', back_populates='property', uselist=False, cascade='all, delete-orphan')
    residential = db.relationship('Residential', back_populates='property', uselist=False, cascade='all, delete-orphan')
    commercial = db.relationship('Commercial', back_populates='property', uselist=False, cascade='all, delete-orphan')
    other_type = db.relationship('OtherProperty', back_populates='property', uselist=False, cascade='all, delete-orphan')

    utilities = db.relationship('Utility', back_populates='property', cascade='all, delete-orphan')
    developments = db.relationship('Development', back_populates='property', cascade='all, delete-orphan')
    ownership_links = db.relationship('Own', back_populates='property', cascade='all, delete-orphan')

    child_links = db.relationship(
        'SubProperty', foreign_keys='SubProperty.super_property_id',
        back_populates='super_property', cascade='all, delete-orphan'
    )
    parent_links = db.relationship(
        'SubProperty', foreign_keys='SubProperty.property_id',
        back_populates='property', cascade='all, delete-orphan'
    )

    offers = db.relationship('Offer', back_populates='property', cascade='all, delete-orphan')
    purchases = db.relationship('Purchase', back_populates='property', cascade='all, delete-orphan')

    @builtins.property
    def owners(self):
        return [link.person for link in self.ownership_links]

    @builtins.property
    def type_names(self):
        names = []
        if self.land:
            names.append('Land')
        if self.residential:
            names.append('Residential')
        if self.commercial:
            names.append('Commercial')
        if self.other_type:
            names.append('Other')
        return names

    @builtins.property
    def type_label(self):
        return ', '.join(self.type_names) or 'Unclassified'

    @builtins.property
    def parents(self):
        return [link.super_property for link in self.parent_links]

    @builtins.property
    def subproperties(self):
        return [link.property for link in self.child_links]

    def location(self):
        return f'{self.city}, {self.province}'


class Land(db.Model):
    __tablename__ = 'land'
    property_id = db.Column(db.Integer, db.ForeignKey('property.property_id', ondelete='CASCADE'), primary_key=True)
    ground_quality = db.Column(db.String(255), default='')
    property = db.relationship('Property', back_populates='land')


class Residential(db.Model):
    __tablename__ = 'residential'
    property_id = db.Column(db.Integer, db.ForeignKey('property.property_id', ondelete='CASCADE'), primary_key=True)
    floor_plan = db.Column(db.String(255), default='')
    number_rooms = db.Column(db.Integer, nullable=True)
    house_number = db.Column(db.Integer, nullable=True)
    property = db.relationship('Property', back_populates='residential')


class Commercial(db.Model):
    __tablename__ = 'commercial'
    property_id = db.Column(db.Integer, db.ForeignKey('property.property_id', ondelete='CASCADE'), primary_key=True)
    power_capacity = db.Column(db.String(255), default='')
    property = db.relationship('Property', back_populates='commercial')


class OtherProperty(db.Model):
    __tablename__ = 'other'
    property_id = db.Column(db.Integer, db.ForeignKey('property.property_id', ondelete='CASCADE'), primary_key=True)
    property = db.relationship('Property', back_populates='other_type')


class SubProperty(db.Model):
    __tablename__ = 'subproperty'
    super_property_id = db.Column(db.Integer, db.ForeignKey('property.property_id', ondelete='CASCADE'), primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('property.property_id', ondelete='CASCADE'), primary_key=True)

    super_property = db.relationship('Property', foreign_keys=[super_property_id], back_populates='child_links')
    property = db.relationship('Property', foreign_keys=[property_id], back_populates='parent_links')


class Utility(db.Model):
    __tablename__ = 'utilities'
    property_id = db.Column(db.Integer, db.ForeignKey('property.property_id', ondelete='CASCADE'), primary_key=True)
    utilities = db.Column(db.String(255), primary_key=True)
    property = db.relationship('Property', back_populates='utilities')


class Development(db.Model):
    __tablename__ = 'development'
    property_id = db.Column(db.Integer, db.ForeignKey('property.property_id', ondelete='CASCADE'), primary_key=True)
    small_development = db.Column(db.String(255), primary_key=True)
    property = db.relationship('Property', back_populates='developments')


class Own(db.Model):
    __tablename__ = 'own'
    person_id = db.Column(db.Integer, db.ForeignKey('people.person_id', ondelete='CASCADE'), primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('property.property_id', ondelete='CASCADE'), primary_key=True)

    person = db.relationship('Person', back_populates='ownership_links')
    property = db.relationship('Property', back_populates='ownership_links')


class AgentFor(db.Model):
    __tablename__ = 'agentfor'

    agent_id = db.Column(db.Integer, primary_key=True)
    license_number = db.Column(db.String(100), primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.person_id', ondelete='CASCADE'), primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(
            ['license_number', 'agent_id'],
            ['realestateagent.license_number', 'realestateagent.person_id'],
            ondelete='CASCADE'
        ),
    )

    agent = db.relationship('RealEstateAgent', back_populates='client_links')
    customer = db.relationship('Customer')


class Offer(db.Model):
    __tablename__ = 'offer'

    offer_number = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('property.property_id', ondelete='CASCADE'), primary_key=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    contract = db.Column(db.String(255), default='Standard purchase offer')
    asking_price = db.Column(db.Integer, nullable=False)
    deadline = db.Column(db.Date, nullable=True)

    # Application-only state used to make the workflow clear in the website.
    status = db.Column(db.String(30), default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    property = db.relationship('Property', back_populates='offers')
    buy_links = db.relationship('Buy', back_populates='offer', cascade='all, delete-orphan')
    sell_links = db.relationship('Sell', back_populates='offer', cascade='all, delete-orphan')
    purchase = db.relationship('Purchase', back_populates='offer', uselist=False)

    @builtins.property
    def buyers(self):
        return [link.buyer.person for link in self.buy_links]

    @builtins.property
    def sellers(self):
        return [link.seller.person for link in self.sell_links]


class Buy(db.Model):
    __tablename__ = 'buy'

    offer_number = db.Column(db.Integer, primary_key=True)
    buyer_id = db.Column(db.Integer, db.ForeignKey('buyer.person_id', ondelete='CASCADE'), primary_key=True)
    property_id = db.Column(db.Integer, primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(
            ['offer_number', 'property_id'],
            ['offer.offer_number', 'offer.property_id'],
            ondelete='CASCADE'
        ),
    )

    offer = db.relationship('Offer', back_populates='buy_links')
    buyer = db.relationship('Buyer', back_populates='buy_links')


class Sell(db.Model):
    __tablename__ = 'sell'

    offer_number = db.Column(db.Integer, primary_key=True)
    seller_id = db.Column(db.Integer, db.ForeignKey('seller.person_id', ondelete='CASCADE'), primary_key=True)
    property_id = db.Column(db.Integer, primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(
            ['offer_number', 'property_id'],
            ['offer.offer_number', 'offer.property_id'],
            ondelete='CASCADE'
        ),
    )

    offer = db.relationship('Offer', back_populates='sell_links')
    seller = db.relationship('Seller', back_populates='sell_links')


class Purchase(db.Model):
    __tablename__ = 'purchase'

    sale_date = db.Column(db.Date, primary_key=True, default=date.today)
    property_id = db.Column(db.Integer, db.ForeignKey('property.property_id'), primary_key=True)
    offer_number = db.Column(db.Integer, nullable=False)
    closing_price = db.Column(db.Integer, nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey('seller.person_id', ondelete='RESTRICT'), nullable=False)
    buyer_id = db.Column(db.Integer, db.ForeignKey('buyer.person_id', ondelete='RESTRICT'), nullable=False)

    __table_args__ = (
        ForeignKeyConstraint(
            ['offer_number', 'property_id'],
            ['offer.offer_number', 'offer.property_id']
        ),
    )

    property = db.relationship('Property', back_populates='purchases')
    offer = db.relationship('Offer', back_populates='purchase')
    seller = db.relationship('Seller', foreign_keys=[seller_id])
    buyer = db.relationship('Buyer', foreign_keys=[buyer_id])
    handling_links = db.relationship('Handling', back_populates='purchase', cascade='all, delete-orphan')

    @builtins.property
    def handling_agents(self):
        return [link.agent for link in self.handling_links]


class Handling(db.Model):
    __tablename__ = 'handling'

    agent_id = db.Column(db.Integer, primary_key=True)
    license_number = db.Column(db.String(100), primary_key=True)
    sale_date = db.Column(db.Date, primary_key=True)
    property_id = db.Column(db.Integer, primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(
            ['license_number', 'agent_id'],
            ['realestateagent.license_number', 'realestateagent.person_id'],
            ondelete='CASCADE'
        ),
        ForeignKeyConstraint(
            ['sale_date', 'property_id'],
            ['purchase.sale_date', 'purchase.property_id'],
            ondelete='CASCADE'
        ),
    )

    agent = db.relationship('RealEstateAgent', back_populates='handling_links')
    purchase = db.relationship('Purchase', back_populates='handling_links')
