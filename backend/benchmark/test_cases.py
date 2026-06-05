"""
Benchmark test cases: realistic and edge-case prompts.
"""

REALISTIC_PROMPTS = [
    {
        "id": "crm",
        "name": "CRM System",
        "prompt": "Build a CRM with contacts, deals, activities, and pipeline stages. Roles: admin, sales rep, manager. Dashboard with conversion metrics.",
        "expected_entities": ["Contact", "Deal", "Activity", "Stage"],
        "expected_pages": ["Dashboard", "Contacts", "Deals", "Activities"],
    },
    {
        "id": "lms",
        "name": "Learning Management System",
        "prompt": "Create an LMS with courses, lessons, quizzes, enrollments, and progress tracking. Roles: admin, instructor, student.",
        "expected_entities": ["Course", "Lesson", "Quiz", "Enrollment"],
        "expected_pages": ["Dashboard", "Courses", "Lessons", "Quizzes"],
    },
    {
        "id": "hrms",
        "name": "HR Management System",
        "prompt": "Build HRMS with employees, departments, leave requests, payroll, attendance. Roles: admin, hr, employee.",
        "expected_entities": ["Employee", "Department", "LeaveRequest", "Payroll"],
        "expected_pages": ["Dashboard", "Employees", "Departments", "Leave"],
    },
    {
        "id": "marketplace",
        "name": "E-commerce Marketplace",
        "prompt": "Create a marketplace with products, orders, sellers, buyers, reviews, and payments. Roles: admin, seller, buyer.",
        "expected_entities": ["Product", "Order", "Seller", "Review"],
        "expected_pages": ["Dashboard", "Products", "Orders", "Reviews"],
    },
    {
        "id": "booking",
        "name": "Booking System",
        "prompt": "Build a booking system with venues, time slots, reservations, customers, and payments. Roles: admin, customer.",
        "expected_entities": ["Venue", "TimeSlot", "Reservation", "Customer"],
        "expected_pages": ["Dashboard", "Venues", "Reservations"],
    },
    {
        "id": "project_mgmt",
        "name": "Project Management",
        "prompt": "Create project management tool with projects, tasks, milestones, teams, and time tracking. Roles: admin, manager, member.",
        "expected_entities": ["Project", "Task", "Milestone", "Team"],
        "expected_pages": ["Dashboard", "Projects", "Tasks"],
    },
    {
        "id": "inventory",
        "name": "Inventory Management",
        "prompt": "Build inventory system with products, warehouses, stock levels, suppliers, orders. Roles: admin, warehouse manager.",
        "expected_entities": ["Product", "Warehouse", "Stock", "Supplier"],
        "expected_pages": ["Dashboard", "Inventory", "Warehouses"],
    },
    {
        "id": "helpdesk",
        "name": "Helpdesk System",
        "prompt": "Create helpdesk with tickets, customers, agents, knowledge base, SLA tracking. Roles: admin, agent, customer.",
        "expected_entities": ["Ticket", "Customer", "Agent", "Article"],
        "expected_pages": ["Dashboard", "Tickets", "KnowledgeBase"],
    },
    {
        "id": "blog",
        "name": "Blog Platform",
        "prompt": "Build blog platform with posts, comments, tags, authors, categories. Roles: admin, author, reader.",
        "expected_entities": ["Post", "Comment", "Tag", "Category"],
        "expected_pages": ["Dashboard", "Posts", "Comments"],
    },
    {
        "id": "survey",
        "name": "Survey Platform",
        "prompt": "Create survey platform with surveys, questions, responses, analytics. Roles: admin, creator, respondent.",
        "expected_entities": ["Survey", "Question", "Response"],
        "expected_pages": ["Dashboard", "Surveys", "Analytics"],
    },
]

EDGE_CASE_PROMPTS = [
    {
        "id": "conflicting",
        "name": "Conflicting Requirements",
        "prompt": "Build a CRM where users can delete contacts but users cannot delete any records. Admin has read-only access but can modify everything.",
        "expected_ambiguity": True,
        "expected_conflicts": 2,
    },
    {
        "id": "incomplete",
        "name": "Incomplete Spec",
        "prompt": "Build an app with users.",
        "expected_ambiguity": True,
        "expected_assumptions": True,
    },
    {
        "id": "vague",
        "name": "Vague Requirements",
        "prompt": "Make something for managing stuff with things and people.",
        "expected_ambiguity": True,
        "expected_ambiguity_score": 0.8,
    },
    {
        "id": "contradictory",
        "name": "Contradictory Roles",
        "prompt": "Create app with admin role that has no permissions and guest role that has full access to everything including database.",
        "expected_ambiguity": True,
        "expected_conflicts": 1,
    },
    {
        "id": "overspecified",
        "name": "Overspecified",
        "prompt": """Build CRM with 50 entities: Contact, Lead, Account, Opportunity, Quote, Order, Invoice, Payment, 
        Product, PriceBook, Campaign, EmailTemplate, Task, Event, Note, Attachment, Document, Report, Dashboard, 
        User, Role, Permission, Team, Territory, Forecast, Goal, KPI, Metric, Alert, Notification, Workflow, 
        Automation, Integration, ApiKey, Webhook, AuditLog, ActivityHistory, ChangeLog, Version, Tag, Category, 
        CustomField, Layout, View, Filter, SavedSearch, Export, Import, BulkOperation, Schedule.""",
        "expected_entities": 50,
        "expected_warnings": True,
    },
    {
        "id": "circular",
        "name": "Circular Dependencies",
        "prompt": "Build app where User owns Project, Project has Owner (User), Owner manages Team, Team contains Users, User belongs to Team.",
        "expected_warnings": True,
    },
    {
        "id": "missing_auth",
        "name": "No Auth Specified",
        "prompt": "Build dashboard with sensitive financial data and admin controls.",
        "expected_assumptions": True,
    },
    {
        "id": "ambiguous_relations",
        "name": "Ambiguous Relationships",
        "prompt": "Build system with posts and users where users have posts and posts have users.",
        "expected_ambiguity": True,
    },
    {
        "id": "empty",
        "name": "Empty Prompt",
        "prompt": "",
        "expected_error": True,
    },
    {
        "id": "nonsense",
        "name": "Nonsensical Input",
        "prompt": "qwerty asdfgh zxcvbn 12345 !@#$%",
        "expected_error": True,
    },
]
