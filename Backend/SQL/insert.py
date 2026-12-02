from datetime import date, datetime

def add_person(cur, first, last, email=None, phone=None):
    cur.execute (
        "INSERT INTO PEOPLE(first_name, last_name, email, phone_number) VALUES (%s, %s, %s, %s)",
        (first, last, email, phone)
    )
    return cur.lastrowid

def add_customer(cur, person_id, is_seller = False, is_buyer = False):
    cur.execute (
        "INSERT INTO CUSTOMER(person_id) VALUES (%s)",
        (person_id)
    )
    if is_seller:
        add_seller(cur, person_id)
    elif is_buyer:
        add_buyer(cur, person_id)

def add_buyer(cur, person_id, desired_property_type=""):
    cur.execute (
        "INSERT INTO BUYER(person_id, desired_property_type) VALUES (%s, %s)",
        (person_id, desired_property_type)
    )

def add_seller(cur, person_id, preferred_communication=""):
    cur.execute (
        "INSERT INTO SELLER(person_id, preferred_communication) VALUES (%s, %s)",
        (person_id, preferred_communication)
    )

def add_agent(cur, person_id, license_number, agency):
    cur.execute (
        "INSERT INTO AGENT(person_id, license_number, agency) VALUES (%s, %s, %s)",
        (person_id, license_number, agency)
    )

def add_client(cur, agent_id, customer_id):
    license_number = cur.execute (
        "SELECT license_number FROM AGENT WHERE agent_id = %s",
        (agent_id)
    )
    cur.execute (
        "INSERT INTO AGENTFOR(agent_id, license_number, customer_id) VALUES (%s, %s, %s)",
        (agent_id, license_number, customer_id)
    )

def add_property_untrusted(cur, description, square_footage, year_built, inspection_report, address):
    cur.execute (
        "INSERT INTO PROPERTY(description, square_footage, year_built, inspection_report, address, reviewed) VALUES (%s, %s, %s, %s, %s, %s)",
        (description, square_footage, year_built, inspection_report, address, False)
    )
    return cur.lastrowid

def add_property_trusted(cur, description, square_footage, year_built, inspection_report, address, is_residential = False, is_commercial = False, is_land = False):
    cur.execute (
        "INSERT INTO PROPERTY(description, square_footage, year_built, inspection_report, address, reviewed) VALUES (%s, %s, %s, %s, %s, %s)",
        (description, square_footage, year_built, inspection_report, address, True)
    )
    if is_residential:
        add_residential_property(cur, cur.lastrowid)
    if is_commercial:
        add_commercial_property(cur, cur.lastrowid)
    if is_land:
        add_land_property(cur, cur.lastrowid)
    if not (is_residential or is_commercial or is_land):
        add_other_property(cur, cur.lastrowid)
    return cur.lastrowid

def add_residential_property(cur, property_id, house_number=0, floorplan=0, num_rooms=0):
    cur.execute (
        "INSERT INTO RESIDENTIAL(property_id, house_number, floorplan, num_rooms) VALUES (%s, %s, %s, %s)",
        (property_id, house_number, floorplan, num_rooms)
    )

def add_commercial_property(cur, property_id, power_capacity=0):
    cur.execute (
        "INSERT INTO COMMERCIAL(property_id, power_capacity) VALUES (%s, %s)",
        (property_id, power_capacity)
    )

def add_land_property(cur, property_id, land_area=0):
    cur.execute (
        "INSERT INTO LAND(property_id, land_area) VALUES (%s, %s)",
        (property_id, land_area)
    )

def add_other_property(cur, property_id):
    cur.execute (
        "INSERT INTO OTHER(property_id) VALUES (%s)",
        (property_id)
    )


def add_offer(cur, offer_number, property_id, asking_price, deadline):
    is_active = deadline <= datetime.now().date()
    cur.execute (
        "INSERT INTO OFFER(offer_number, property_id, is_active, asking_price, deadline) VALUES (%s, %s, %s, %s, %s)",
        (offer_number, property_id, is_active, asking_price, deadline)
    )