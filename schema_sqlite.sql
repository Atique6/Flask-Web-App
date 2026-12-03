PRAGMA foreign_keys = ON;

CREATE TABLE people (
    person_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name VARCHAR(255) NOT NULL,
    last_name VARCHAR(255) NOT NULL DEFAULT '',
    email VARCHAR(255) NOT NULL UNIQUE,
    phone_number VARCHAR(255) DEFAULT '',
    password VARCHAR(255) NOT NULL
);

CREATE TABLE customer (
    person_id INTEGER PRIMARY KEY,
    FOREIGN KEY (person_id) REFERENCES people(person_id) ON DELETE CASCADE
);

CREATE TABLE buyer (
    person_id INTEGER PRIMARY KEY,
    preferred_property VARCHAR(255) DEFAULT '',
    FOREIGN KEY (person_id) REFERENCES people(person_id) ON DELETE CASCADE
);

CREATE TABLE seller (
    person_id INTEGER PRIMARY KEY,
    preferred_communication VARCHAR(255) DEFAULT 'Email',
    FOREIGN KEY (person_id) REFERENCES people(person_id) ON DELETE CASCADE
);

CREATE TABLE realestateagent (
    license_number VARCHAR(100),
    person_id INTEGER,
    agency VARCHAR(255) DEFAULT '',
    PRIMARY KEY (license_number, person_id),
    FOREIGN KEY (person_id) REFERENCES people(person_id) ON DELETE CASCADE
);

CREATE TABLE property (
    property_id INTEGER PRIMARY KEY AUTOINCREMENT,
    description VARCHAR(255) DEFAULT '',
    square_footage INTEGER NOT NULL,
    year_built INTEGER,
    inspection_report VARCHAR(255) DEFAULT 'Not yet provided',
    address VARCHAR(255) NOT NULL,
    reviewed BOOLEAN NOT NULL DEFAULT 0,
    title VARCHAR(150) NOT NULL,
    city VARCHAR(100) DEFAULT 'Calgary',
    province VARCHAR(50) DEFAULT 'AB',
    current_price INTEGER NOT NULL DEFAULT 0,
    image_filename VARCHAR(120) DEFAULT 'property1.jpg'
);

CREATE TABLE land (
    property_id INTEGER PRIMARY KEY,
    ground_quality VARCHAR(255) DEFAULT '',
    FOREIGN KEY (property_id) REFERENCES property(property_id) ON DELETE CASCADE
);

CREATE TABLE residential (
    property_id INTEGER PRIMARY KEY,
    floor_plan VARCHAR(255) DEFAULT '',
    number_rooms INTEGER,
    house_number INTEGER,
    FOREIGN KEY (property_id) REFERENCES property(property_id) ON DELETE CASCADE
);

CREATE TABLE commercial (
    property_id INTEGER PRIMARY KEY,
    power_capacity VARCHAR(255) DEFAULT '',
    FOREIGN KEY (property_id) REFERENCES property(property_id) ON DELETE CASCADE
);

CREATE TABLE other (
    property_id INTEGER PRIMARY KEY,
    FOREIGN KEY (property_id) REFERENCES property(property_id) ON DELETE CASCADE
);

CREATE TABLE subproperty (
    super_property_id INTEGER,
    property_id INTEGER,
    PRIMARY KEY (super_property_id, property_id),
    FOREIGN KEY (super_property_id) REFERENCES property(property_id) ON DELETE CASCADE,
    FOREIGN KEY (property_id) REFERENCES property(property_id) ON DELETE CASCADE
);

CREATE TABLE utilities (
    property_id INTEGER,
    utilities VARCHAR(255),
    PRIMARY KEY (property_id, utilities),
    FOREIGN KEY (property_id) REFERENCES property(property_id) ON DELETE CASCADE
);

CREATE TABLE development (
    property_id INTEGER,
    small_development VARCHAR(255),
    PRIMARY KEY (property_id, small_development),
    FOREIGN KEY (property_id) REFERENCES property(property_id) ON DELETE CASCADE
);

CREATE TABLE own (
    person_id INTEGER,
    property_id INTEGER,
    PRIMARY KEY (person_id, property_id),
    FOREIGN KEY (person_id) REFERENCES people(person_id) ON DELETE CASCADE,
    FOREIGN KEY (property_id) REFERENCES property(property_id) ON DELETE CASCADE
);

CREATE TABLE agentfor (
    agent_id INTEGER,
    license_number VARCHAR(100),
    customer_id INTEGER,
    PRIMARY KEY (agent_id, license_number, customer_id),
    FOREIGN KEY (license_number, agent_id)
        REFERENCES realestateagent(license_number, person_id) ON DELETE CASCADE,
    FOREIGN KEY (customer_id) REFERENCES customer(person_id) ON DELETE CASCADE
);

CREATE TABLE offer (
    offer_number INTEGER,
    property_id INTEGER,
    is_active BOOLEAN NOT NULL DEFAULT 1,
    contract VARCHAR(255) DEFAULT 'Standard purchase offer',
    asking_price INTEGER NOT NULL,
    deadline DATE,
    status VARCHAR(30) DEFAULT 'Pending',
    created_at DATETIME,
    PRIMARY KEY (offer_number, property_id),
    FOREIGN KEY (property_id) REFERENCES property(property_id) ON DELETE CASCADE
);

CREATE TABLE buy (
    offer_number INTEGER,
    buyer_id INTEGER,
    property_id INTEGER,
    PRIMARY KEY (offer_number, buyer_id, property_id),
    FOREIGN KEY (offer_number, property_id)
        REFERENCES offer(offer_number, property_id) ON DELETE CASCADE,
    FOREIGN KEY (buyer_id) REFERENCES buyer(person_id) ON DELETE CASCADE
);

CREATE TABLE sell (
    offer_number INTEGER,
    seller_id INTEGER,
    property_id INTEGER,
    PRIMARY KEY (offer_number, seller_id, property_id),
    FOREIGN KEY (offer_number, property_id)
        REFERENCES offer(offer_number, property_id) ON DELETE CASCADE,
    FOREIGN KEY (seller_id) REFERENCES seller(person_id) ON DELETE CASCADE
);

CREATE TABLE purchase (
    sale_date DATE,
    property_id INTEGER,
    offer_number INTEGER NOT NULL,
    closing_price INTEGER NOT NULL,
    seller_id INTEGER NOT NULL,
    buyer_id INTEGER NOT NULL,
    PRIMARY KEY (sale_date, property_id),
    FOREIGN KEY (property_id) REFERENCES property(property_id),
    FOREIGN KEY (offer_number, property_id)
        REFERENCES offer(offer_number, property_id),
    FOREIGN KEY (seller_id) REFERENCES seller(person_id) ON DELETE RESTRICT,
    FOREIGN KEY (buyer_id) REFERENCES buyer(person_id) ON DELETE RESTRICT
);

CREATE TABLE handling (
    agent_id INTEGER,
    license_number VARCHAR(100),
    sale_date DATE,
    property_id INTEGER,
    PRIMARY KEY (agent_id, license_number, sale_date, property_id),
    FOREIGN KEY (license_number, agent_id)
        REFERENCES realestateagent(license_number, person_id) ON DELETE CASCADE,
    FOREIGN KEY (sale_date, property_id)
        REFERENCES purchase(sale_date, property_id) ON DELETE CASCADE
);
