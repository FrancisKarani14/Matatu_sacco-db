from sqlalchemy import Column, Integer, String, ForeignKey, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

Base = declarative_base()


class Sacco(Base):
    __tablename__ = "saccos"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False, unique=True)
    location = Column(String, nullable=False)

    # One-to-many: Sacco → Routes
    routes = relationship("Route", back_populates="sacco")


class Route(Base):
    __tablename__ = "routes"

    id = Column(Integer, primary_key=True)
    start_location = Column(String, nullable=False)
    stop_location = Column(String, nullable=False)
    sacco_id = Column(Integer, ForeignKey("saccos.id"))

    # Two-way link
    sacco = relationship("Sacco", back_populates="routes")
    cars = relationship("Car", back_populates="route")  # One-to-many


class Car(Base):
    __tablename__ = "cars"

    id = Column(Integer, primary_key=True)
    plate_number = Column(String, nullable=False, unique=True)
    driver_name = Column(String, nullable=False)
    route_id = Column(Integer, ForeignKey("routes.id"))

    # Two-way link
    route = relationship("Route", back_populates="cars")


# ---------------------- DB Setup ----------------------
engine = create_engine("sqlite:///sacco.db", echo=True)
Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
session = Session()


# ---------------------- Helpers ----------------------
def get_or_create_sacco(name, location):
    sacco = session.query(Sacco).filter_by(name=name).first()
    if not sacco:
        sacco = Sacco(name=name, location=location)
        session.add(sacco)
        session.commit()
        print(f"Sacco '{name}' created ✅")
    else:
        print(f"Sacco '{name}' already exists ✅")
    return sacco


def get_or_create_route(start, stop, sacco_id):
    route = (
        session.query(Route)
        .filter_by(start_location=start, stop_location=stop, sacco_id=sacco_id)
        .first()
    )
    if not route:
        route = Route(start_location=start,
                      stop_location=stop, sacco_id=sacco_id)
        session.add(route)
        session.commit()
        print(f"Route {start} → {stop} created ✅")
    else:
        print(f"Route {start} → {stop} already exists ✅")
    return route


# ---------------------- Usage ----------------------
# Create or get sacco
sacco1 = get_or_create_sacco("Kencom", "Nairobi")

# Create or get routes
routes_to_add = [
    ("CBD", "Westlands"),
    ("CBD", "Kasarani"),
    ("CBD", "Ngong"),
]

for start, stop in routes_to_add:
    get_or_create_route(start, stop, sacco1.id)

# ✅ Get an existing route
route = session.query(Route).filter_by(
    start_location="CBD", stop_location="Westlands").first()

if route:
    # ✅ Prepare cars for that route
    cars = [
        Car(plate_number="KAA 123A", driver_name="John Doe", route_id=route.id),
        Car(plate_number="KBB 456B", driver_name="Jane Mwangi", route_id=route.id),
        Car(plate_number="KCC 789C", driver_name="Peter Otieno", route_id=route.id),
    ]

    # ✅ Add cars in one go
    session.add_all(cars)
    session.commit()
    print("Cars added successfully to Westlands route")
else:
    print("Route not found!")
