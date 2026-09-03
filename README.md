\# 🚀 RevenuePilot



\### AI-Powered Conversational Commerce Assistant



RevenuePilot is an AI-powered shopping assistant that helps users discover products, compare options, manage their cart, receive complementary product recommendations, and complete payments through Razorpay — all using natural-language conversation.



Instead of navigating through multiple pages and filters, users can simply tell RevenuePilot what they want.



> \*\*"I need running shoes under ₹4,000"\*\*



RevenuePilot understands the request, searches the merchant catalog, recommends suitable products, and can add selected products to the cart through conversation.



\---



\## ✨ Key Features



\### 🤖 AI Shopping Assistant



Interact with RevenuePilot using natural language instead of traditional search and filtering.



Example:



```text

I need running shoes under ₹4,000



The assistant searches the available product catalog and returns relevant products within the requested budget.



🔎 Natural-Language Product Search



RevenuePilot understands shopping requests involving:



Product names

Categories

Price limits

Product-related keywords

Common product synonyms



Example queries:



Show me running shoes

I need fitness products under ₹2000

Find shoes below ₹4000

🛒 Conversational Cart Management



Users can manage their shopping cart through natural language.



Supported actions include:



Add products

Add multiple quantities

Remove products

View cart

Update quantities

Continue shopping



Example:



Add 2 AeroFit Running T-Shirts



or:



Remove the running shoes

🧠 Conversational Context



RevenuePilot remembers products from the latest search, allowing follow-up commands such as:



Show me running shoes under ₹4000



Then:



Add the first one



The assistant understands that "the first one" refers to the first product from the previous search.



💡 Complementary Product Recommendations



RevenuePilot can recommend complementary products after a user selects an item.



For example:



User: Add running shoes



RevenuePilot may suggest a related product such as running socks.



The user can choose whether to accept the recommendation.



💳 Razorpay Test Payment Integration



RevenuePilot includes a complete Razorpay payment flow using Razorpay Test Mode.



The payment workflow is:



Cart

&#x20; ↓

Checkout

&#x20; ↓

Create Razorpay Order

&#x20; ↓

Razorpay Checkout

&#x20; ↓

Payment

&#x20; ↓

Server-Side Signature Verification

&#x20; ↓

Create Application Order

&#x20; ↓

Order Confirmation



Payment is only considered successful after the server verifies the Razorpay payment signature.



Note: Razorpay is configured in Test Mode, so no real money is involved during development and demonstration.



🔐 Secure Payment Verification



RevenuePilot does not create a completed application order simply because the browser reports a successful payment.



The backend verifies:



Razorpay Order ID

Razorpay Payment ID

Razorpay Signature

Server-created order information



Only after successful verification is the order created in the application database.



📦 Order Management



After a successful payment, users can:



View order confirmation

See Order ID

See payment status

See payment ID

View purchased products

See total amount

Access order history

🎨 Modern E-Commerce UI



The application includes a responsive, modern interface with:



AI shopping assistant

Product cards

Product imagery

Live cart preview

Cart page

Checkout page

Payment interface

Order confirmation

Order history

Responsive mobile layouts

🏗️ System Architecture

&#x20;                   ┌─────────────────────┐

&#x20;                   │      User           │

&#x20;                   │ Natural Language    │

&#x20;                   └──────────┬──────────┘

&#x20;                              │

&#x20;                              ▼

&#x20;                   ┌─────────────────────┐

&#x20;                   │   RevenuePilot UI   │

&#x20;                   │   HTML / CSS / JS    │

&#x20;                   └──────────┬──────────┘

&#x20;                              │

&#x20;                              ▼

&#x20;                   ┌─────────────────────┐

&#x20;                   │     Flask App       │

&#x20;                   │     REST Routes     │

&#x20;                   └──────────┬──────────┘

&#x20;                              │

&#x20;                ┌─────────────┴─────────────┐

&#x20;                │                           │

&#x20;                ▼                           ▼

&#x20;      ┌──────────────────┐        ┌──────────────────┐

&#x20;      │    AI Agent      │        │   Cart / Orders  │

&#x20;      │     Ollama       │        │   Business Logic │

&#x20;      │    llama3.2:3b   │        └────────┬─────────┘

&#x20;      └────────┬─────────┘                 │

&#x20;               │                           ▼

&#x20;               │                 ┌──────────────────┐

&#x20;               │                 │      SQLite      │

&#x20;               │                 │     Database     │

&#x20;               │                 └──────────────────┘

&#x20;               │

&#x20;               ▼

&#x20;      ┌──────────────────┐

&#x20;      │ Product Search   │

&#x20;      │ Recommendations  │

&#x20;      │ Intent Handling  │

&#x20;      └──────────────────┘



&#x20;                              │

&#x20;                              ▼

&#x20;                   ┌─────────────────────┐

&#x20;                   │      Razorpay       │

&#x20;                   │     Test Mode       │

&#x20;                   └─────────────────────┘

🧩 AI Agent Workflow



RevenuePilot follows an agent-style workflow for handling shopping requests.



User Request

&#x20;    │

&#x20;    ▼

Understand Intent

&#x20;    │

&#x20;    ├── Search Products

&#x20;    │

&#x20;    ├── Add to Cart

&#x20;    │

&#x20;    ├── Remove from Cart

&#x20;    │

&#x20;    ├── View Cart

&#x20;    │

&#x20;    └── Product Details

&#x20;    │

&#x20;    ▼

Execute Backend Tool

&#x20;    │

&#x20;    ▼

Validate Product / Stock / Price

&#x20;    │

&#x20;    ▼

Update Cart or Return Results

&#x20;    │

&#x20;    ▼

Generate Natural-Language Response



This separates AI decision-making from important backend operations such as price calculation, stock validation, cart updates, and payment verification.



🛠️ Technology Stack

Frontend

HTML5

CSS3

JavaScript

Responsive UI

Backend

Python

Flask

Flask-SQLAlchemy

AI

Ollama

Llama 3.2 3B

Natural-language intent handling

Conversational product discovery

Database

SQLite

SQLAlchemy ORM

Payments

Razorpay Test Mode

Razorpay Checkout

Server-side payment signature verification

Development

Git

GitHub

VS Code

Python Virtual Environment

📁 Project Structure

Revenue-Pilot/

│

├── app.py

├── config.py

├── extensions.py

├── seed.py

├── requirements.txt

├── .gitignore

│

├── models/

│   ├── \_\_init\_\_.py

│   ├── cart.py

│   ├── order.py

│   └── product.py

│

├── services/

│   ├── ai\_service.py

│   └── tools.py

│

├── routes/

│   └── \_\_init\_\_.py

│

├── static/

│   ├── css/

│   │   └── style.css

│   │

│   └── js/

│       └── app.js

│

└── templates/

&#x20;   ├── index.html

&#x20;   ├── cart.html

&#x20;   ├── checkout.html

&#x20;   ├── orders.html

&#x20;   └── order\_success.html

⚙️ Getting Started

1\. Clone the Repository

git clone https://github.com/NSrivastava1012/Revenue-Pilot.git



Navigate into the project:



cd Revenue-Pilot

2\. Create a Virtual Environment



Windows:



python -m venv venv



Activate it:



venv\\Scripts\\Activate.ps1



If PowerShell blocks script execution, you can activate the environment using:



venv\\Scripts\\activate.bat

3\. Install Dependencies

pip install -r requirements.txt

🤖 Configure Ollama



RevenuePilot uses Ollama for local AI inference.



Install Ollama and make sure the Ollama service is running.



Then download the model:



ollama pull llama3.2:3b



Verify that Ollama is running:



ollama list



The application expects Ollama at:



http://localhost:11434

🔐 Environment Variables



Create a .env file in the project root:



FLASK\_SECRET\_KEY=your-secret-key



RAZORPAY\_KEY\_ID=your-razorpay-test-key-id

RAZORPAY\_KEY\_SECRET=your-razorpay-test-key-secret

Important



Never commit .env to GitHub.



The repository .gitignore already excludes:



.env

venv/

.venv/

\_\_pycache\_\_/

\*.pyc

instance/

💳 Razorpay Test Mode



RevenuePilot uses Razorpay Test Mode for development and demonstration.



Use your Razorpay Test API credentials in .env.



Do not use production credentials while testing the project.



The application creates a Razorpay order from the server and verifies the payment signature before creating the final application order.



🗄️ Database Setup



The application uses SQLite through Flask-SQLAlchemy.



If the project requires database initialization or sample products, run:



python seed.py



The database is stored locally and is intentionally excluded from GitHub.



▶️ Run the Application



Start Flask with:



python app.py



Then open:



http://127.0.0.1:5000

💬 Example AI Queries



Try these examples after starting the application.



Product Search

I need running shoes under ₹4000

Show me fitness products

Find products under ₹2000

Add to Cart

Add AeroFit Running T-Shirt

Add 2 AeroFit Running T-Shirts

Conversational Selection

Show me running shoes under ₹4000



Then:



Add the first one

Cart

Show my cart

What is in my cart?

Remove

Remove the running shoes

Checkout



After adding products:



Proceed to checkout



Then complete the payment using Razorpay Test Mode.



🛡️ Backend Validation



RevenuePilot keeps important business logic on the backend rather than trusting AI-generated values.



For example:



AI

&#x20;↓

Selects Product ID

&#x20;↓

Backend

&#x20;↓

Checks Product

&#x20;↓

Checks Stock

&#x20;↓

Uses Database Price

&#x20;↓

Updates Cart



The AI does not control the final product price.



Similarly, payment completion follows:



Browser Payment Result

&#x20;         ↓

Backend Verification

&#x20;         ↓

Razorpay Signature Check

&#x20;         ↓

Verified?

&#x20;     ↙       ↘

&#x20;   Yes        No

&#x20;    ↓          ↓

Create Order   Reject



This design helps prevent invalid prices, unavailable products, and unverified payments from being treated as successful transactions.



🧪 Testing Checklist



Before demonstrating the project, verify the following:



AI

&#x20;Product search

&#x20;Price filtering

&#x20;Natural-language queries

&#x20;Product selection

&#x20;"Add the first one"

&#x20;Quantity handling

Cart

&#x20;Add product from AI

&#x20;Add product from product card

&#x20;Remove product

&#x20;View cart

&#x20;Update quantity

&#x20;Live cart count

&#x20;Live cart total

Checkout

&#x20;Checkout page

&#x20;Razorpay order creation

&#x20;Razorpay Checkout

&#x20;Payment verification

&#x20;Order creation after successful verification

Orders

&#x20;Order confirmation

&#x20;Payment ID

&#x20;Paid status

&#x20;Order history

Security

&#x20;.env excluded from Git

&#x20;Virtual environment excluded

&#x20;Local database excluded

&#x20;Payment signature verification

&#x20;Backend price calculation

🌟 What Makes RevenuePilot Different?



Traditional e-commerce usually follows:



Search

&#x20; ↓

Filters

&#x20; ↓

Product Page

&#x20; ↓

Add to Cart

&#x20; ↓

Checkout



RevenuePilot changes this into:



Tell the AI what you need

&#x20;         ↓

AI understands your intent

&#x20;         ↓

Finds relevant products

&#x20;         ↓

Recommends complementary products

&#x20;         ↓

Manages your cart

&#x20;         ↓

Completes checkout



The goal is to make online shopping feel more like having a personal shopping assistant than navigating a traditional storefront.



🔮 Future Scope



Potential future improvements include:



Personalized recommendations based on purchase history

Multi-user authentication

Persistent conversational memory

Semantic/vector product search

Real-time inventory synchronization

Advanced recommendation models

Product reviews and sentiment analysis

Multiple payment providers

Order tracking

Voice-based shopping

Multi-language shopping assistant

Merchant analytics dashboard

Customer behavior analytics

Production payment integration

📸 Screenshots



Add screenshots of the following pages to this section:



Home / AI Shopping Assistant

Add screenshot here

Product Search

Add screenshot here

Cart

Add screenshot here

Checkout

Add screenshot here

Razorpay Payment

Add screenshot here

Order Confirmation

Add screenshot here

Order History

Add screenshot here

🎯 Demo Flow



A recommended hackathon demonstration:



1\. Open RevenuePilot

&#x20;       ↓

2\. Ask:

&#x20;  "I need running shoes under ₹4000"

&#x20;       ↓

3\. AI searches the catalog

&#x20;       ↓

4\. Show recommended products

&#x20;       ↓

5\. Ask:

&#x20;  "Add the first one"

&#x20;       ↓

6\. AI adds the selected product

&#x20;       ↓

7\. Show complementary recommendation

&#x20;       ↓

8\. Open Cart

&#x20;       ↓

9\. Proceed to Checkout

&#x20;       ↓

10\. Open Razorpay Test Checkout

&#x20;       ↓

11\. Complete Test Payment

&#x20;       ↓

12\. Server verifies payment signature

&#x20;       ↓

13\. Order is created

&#x20;       ↓

14\. Show Order Confirmation

&#x20;       ↓

15\. Open Order History



This demonstrates the complete journey from AI discovery → agent action → cart → payment → verified order.



🏆 Project Highlights

Area	Implementation

AI Assistant	Ollama + Llama 3.2 3B

Product Search	Natural-language catalog search

Agent Actions	Search, add, remove, cart

Context	Previous search product selection

Recommendations	Complementary products

Backend	Flask

Database	SQLite + SQLAlchemy

Frontend	HTML, CSS, JavaScript

Payments	Razorpay Test Mode

Payment Security	Server-side signature verification

Orders	Order confirmation + history

Deployment Mode	Local development / demonstration

👩‍💻 Project



RevenuePilot

AI-Powered Conversational Commerce Assistant



Built as an AI/agentic commerce project demonstrating how conversational AI can simplify product discovery, shopping-cart management, recommendations, and payment workflows.



📄 License



This project is intended for educational, hackathon, and demonstration purposes.



⭐ If you found this project interesting, consider giving the repository a star!

