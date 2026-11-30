CREATE DATABASE IF NOT EXISTS HOMEGRID;

USE HOMEGRID;

CREATE TABLE PROPERTY (
    property_id INT AUTO_INCREMENT PRIMARY KEY,
    description VARCHAR(255),
    square_footage INT,
    year_built INT,
    inspection_report VARCHAR(255),
    address VARCHAR(255),
    reviewed BOOL
);

CREATE TABLE SUBPROPERTY (
    super_property_id INT,
    property_id INT,
    PRIMARY KEY (super_property_id, property_id),
    FOREIGN KEY (super_property_id) REFERENCES PROPERTY(property_id) ON DELETE CASCADE,
    FOREIGN KEY (property_id) REFERENCES PROPERTY(property_id) ON DELETE CASCADE
);

CREATE TABLE LAND (
    property_id INT NOT NULL PRIMARY KEY,
    ground_quality VARCHAR(255),
    FOREIGN KEY (property_id) REFERENCES PROPERTY(property_id)
);

CREATE TABLE RESIDENTIAL (
    property_id INT NOT NULL PRIMARY KEY,
    floor_plan VARCHAR(255),
    number_rooms INT,
    house_number INT,
    FOREIGN KEY (property_id) REFERENCES PROPERTY(property_id)
);

CREATE TABLE COMMERCIAL (
    property_id INT NOT NULL PRIMARY KEY,
    power_capacity VARCHAR(255),
    FOREIGN KEY (property_id) REFERENCES PROPERTY(property_id)
);

CREATE TABLE OTHER (
    property_id INT NOT NULL PRIMARY KEY,
    FOREIGN KEY (property_id) REFERENCES PROPERTY(property_id)
);

CREATE TABLE PEOPLE (
    person_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(255),
    last_name VARCHAR(255),
    email VARCHAR(255),
    phone_number VARCHAR(255)
);

CREATE TABLE REALESTATEAGENT (
    license_number INT,
    person_id INT,
    agency VARCHAR(255),
    PRIMARY KEY (license_number, person_id),
    FOREIGN KEY (person_id) REFERENCES PEOPLE(person_id) ON DELETE CASCADE
);

CREATE TABLE CUSTOMER (
    person_id INT NOT NULL PRIMARY KEY,
    FOREIGN KEY (person_id) REFERENCES PEOPLE(person_id)
);

CREATE TABLE SELLER (
    person_id INT NOT NULL PRIMARY KEY,
    preferred_communication VARCHAR(255),
    FOREIGN KEY (person_id) REFERENCES PEOPLE(person_id)
);

CREATE TABLE BUYER (
    person_id INT NOT NULL PRIMARY KEY,
    preferred_property VARCHAR(255),
    FOREIGN KEY (person_id) REFERENCES PEOPLE(person_id)
);

CREATE TABLE OFFER(
    offer_number INT,
    property_id INT,
    is_active BOOL,
    contract VARCHAR(255),
    asking_price INT,
    deadline DATE,
    PRIMARY KEY (offer_number, property_id),
    FOREIGN KEY (property_id) REFERENCES PROPERTY(property_id) ON DELETE CASCADE
);

CREATE TABLE PURCHASE (
    sale_date DATE,
    property_id INT,
    offer_number INT,
    closing_price INT,
    seller_id INT,
    buyer_id INT,
    PRIMARY KEY (sale_date, property_id),
    FOREIGN KEY (property_id) REFERENCES PROPERTY(property_id),
    FOREIGN KEY (offer_number) REFERENCES OFFER(offer_number),
    FOREIGN KEY (seller_id) REFERENCES SELLER(person_id) ON DELETE RESTRICT,
    FOREIGN KEY (buyer_id) REFERENCES BUYER(person_id) ON DELETE RESTRICT
);

CREATE TABLE OWN (
    property_id INT,
    person_id INT,
    PRIMARY KEY (person_id, property_id),
    FOREIGN KEY (property_id) REFERENCES PROPERTY(property_id) ON DELETE CASCADE,
    FOREIGN KEY (person_id) REFERENCES PEOPLE(person_id) ON DELETE CASCADE
);

CREATE TABLE AGENTFOR (
    agent_id INT,
    license_number INT,
    customer_id INT,
    PRIMARY KEY (agent_id, license_number, customer_id),
    FOREIGN KEY (agent_id) REFERENCES REALESTATEAGENT(person_id),
    FOREIGN KEY (license_number) REFERENCES REALESTATEAGENT(license_number) ON DELETE CASCADE,
    FOREIGN KEY (customer_id) REFERENCES CUSTOMER(person_id) ON DELETE CASCADE
);

CREATE TABLE SELL (
    offer_number INT,
    seller_id INT,
    property_id INT,
    PRIMARY KEY (offer_number, seller_id, property_id),
    FOREIGN KEY (offer_number) REFERENCES OFFER(offer_number),
    FOREIGN KEY (seller_id) REFERENCES SELLER(person_id) ON DELETE CASCADE,
    FOREIGN KEY (property_id) REFERENCES PROPERTY(property_id) ON DELETE CASCADE
);

CREATE TABLE BUY (
    offer_number INT,
    buyer_id INT,
    property_id INT,
    PRIMARY KEY (offer_number, buyer_id, property_id),
    FOREIGN KEY (offer_number, property_id) REFERENCES OFFER(offer_number, property_id) ON DELETE CASCADE,
    FOREIGN KEY (buyer_id) REFERENCES BUYER(person_id) ON DELETE CASCADE
);

CREATE TABLE HANDLING (
    agent_id INT,
    license_number INT,
    sale_date DATE,
    property_id INT,
    PRIMARY KEY (agent_id, license_number, sale_date, property_id),
    FOREIGN KEY (agent_id) REFERENCES REALESTATEAGENT(person_id) ON DELETE CASCADE,
    FOREIGN KEY (license_number) REFERENCES REALESTATEAGENT(license_number) ON DELETE CASCADE,
    FOREIGN KEY (property_id) REFERENCES PROPERTY(property_id) ON DELETE CASCADE
);

CREATE TABLE UTILITIES (
    property_id INT,
    utilities VARCHAR(255),
    PRIMARY KEY (property_id, utilities),
    FOREIGN KEY (property_id) REFERENCES PROPERTY(property_id) ON DELETE CASCADE
);

CREATE TABLE DEVELOPMENT (
    property_id INT,
    small_development VARCHAR(255),
    PRIMARY KEY (property_id, small_development),
    FOREIGN KEY (property_id) REFERENCES PROPERTY(property_id) ON DELETE CASCADE
);