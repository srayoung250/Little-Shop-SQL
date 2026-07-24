from sqlalchemy import Column, ForeignKey, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# Part 1: Setup
engine = create_engine('mysql+mysqlconnector://root:password@localhost/shop')
Base = declarative_base()
Session = sessionmaker(bind=engine)
session = Session()

# Part 2: Define Tables


class User(Base):
  __tablename__ = 'users'

  id = Column(Integer, primary_key=True)
  name = Column(String(100)) 
  email = Column(String(100), unique=True)  

  orders = relationship('Order', back_populates='user', cascade='all, delete')


class Product(Base):
  __tablename__ = 'products'

  id = Column(Integer, primary_key=True)
  name = Column(String(100))
  price = Column(Integer)

  orders = relationship('Order', back_populates='product')


class Order(Base):
  __tablename__ = 'orders'

  id = Column(Integer, primary_key=True)
  user_id = Column(Integer, ForeignKey('users.id'))
  product_id = Column(Integer, ForeignKey('products.id'))
  quantity = Column(Integer)
  shipped = Column(
      Integer, default=0
  )  # Bonus: Boolean/Integer representing shipped status (0 = False, 1 = True)

  # Relationships back to User and Product
  user = relationship('User', back_populates='orders')
  product = relationship('Product', back_populates='orders')


# Part 3: Create Tables
Base.metadata.create_all(engine)
print('Tables created successfully!')

# Part 4: Insert Data
# Clear out any existing dummy data if re-running the script
session.query(Order).delete()
session.query(User).delete()
session.query(Product).delete()
session.commit()

# Add Users
user1 = User(name='Alice Smith', email='alice@example.com')
user2 = User(name='Bob Jones', email='bob@example.com')
session.add_all([user1, user2])

# Add Products
prod1 = Product(name='Mechanical Keyboard', price=80)
prod2 = Product(name='Gaming Mouse', price=50)
prod3 = Product(name='USB-C Hub', price=30)
session.add_all([prod1, prod2, prod3])
session.commit()  # Commit to generate IDs

# Add Orders (with mix of shipped status for bonus)
order1 = Order(
    user_id=user1.id, product_id=prod1.id, quantity=1, shipped=1
)  # Shipped
order2 = Order(
    user_id=user1.id, product_id=prod3.id, quantity=2, shipped=0
)  # Not shipped
order3 = Order(
    user_id=user2.id, product_id=prod2.id, quantity=1, shipped=0
)  # Not shipped
order4 = Order(
    user_id=user2.id, product_id=prod3.id, quantity=3, shipped=1
)  # Shipped
session.add_all([order1, order2, order3, order4])
session.commit()
print('Data inserted successfully!\n')

# Part 5: Queries

print('--- 1. Retrieve All Users ---')
users = session.query(User).all()
for u in users:
  print(f'User ID: {u.id}, Name: {u.name}, Email: {u.email}')

print('\n--- 2. Retrieve All Products ---')
products = session.query(Product).all()
for p in products:
  print(f'Product: {p.name}, Price: ${p.price}')

print('\n--- 3. Retrieve All Orders (with details) ---')
orders = session.query(Order).all()
for o in orders:
  print(
      f'Order #{o.id} | User: {o.user.name} | Product:'
      f' {o.product.name} | Quantity: {o.quantity}'
  )

print('\n--- 4. Update a Product Price ---')
target_product = (
    session.query(Product).filter_by(name='Gaming Mouse').first()
)
if target_product:
  print(f'Old Price for {target_product.name}: ${target_product.price}')
  target_product.price = 55  # Update price
  session.commit()
  print(f'New Price for {target_product.name}: ${target_product.price}')

print('\n--- 5. Delete a User by ID ---')
# Let's delete user2 (Bob)
user_to_delete = session.query(User).filter_by(name='Bob Jones').first()
if user_to_delete:
  print(f'Deleting user: {user_to_delete.name}')
  session.delete(user_to_delete)
  session.commit()

# Verify remaining users
print('Remaining Users after deletion:')
for u in session.query(User).all():
  print(f'- {u.name}')


# Part 6: Bonus Queries
print('\n--- Bonus 1: Query all orders that are not shipped ---')
unshipped_orders = session.query(Order).filter_by(shipped=0).all()
for o in unshipped_orders:
  print(
      f'Unshipped Order ID: {o.id} (Product: {o.product.name}, Qty:'
      f' {o.quantity})'
  )

print('\n--- Bonus 2: Count the total number of orders per user ---')
from sqlalchemy import func

order_counts = (
    session.query(User.name, func.count(Order.id))
    .outerjoin(Order)
    .group_by(User.id)
    .all()
)
for name, count in order_counts:
  print(f'User: {name} | Total Orders: {count}')