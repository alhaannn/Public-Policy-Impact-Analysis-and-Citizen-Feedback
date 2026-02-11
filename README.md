# 🏛️ Public Policy Impact Analysis and Citizen Feedback Platform

An AI-driven full-stack web platform that analyzes public policies and evaluates their real-world impact using citizen feedback and open governance data. The system leverages Natural Language Processing (NLP) and Machine Learning to generate actionable insights for policymakers.

![Django](https://img.shields.io/badge/Django-6.0-green)
![Python](https://img.shields.io/badge/Python-3.8+-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 📋 Table of Contents

- [Features](#features)
- [Technology Stack](#technology-stack)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Contributing](#contributing)
- [License](#license)

## ✨ Features

The platform includes **8 core AI-powered features**:

1. **📊 Public Policy Data Management** - Storage and organization of policy documents, objectives, timelines, and metadata
2. **💬 Citizen Feedback Collection & Aggregation** - Centralized handling of feedback from surveys, forums, and grievances
3. **🤖 AI-Based Sentiment Analysis Engine** - NLP models to classify feedback as positive, negative, or neutral
4. **📈 Policy Impact Scoring System** - AI-driven computation of impact scores based on feedback trends
5. **🔍 Topic Modeling & Issue Identification** - Automatic extraction of key issues and themes from citizen feedback
6. **📅 Temporal Impact Trend Analysis** - Analysis of how public opinion changes over time after policy implementation
7. **📊 Interactive Analytics & Visualization Dashboard** - Graphs, heatmaps, and summaries for clear insights
8. **📄 Policy Evaluation & Insight Reports** - Auto-generated reports highlighting strengths, weaknesses, and improvement areas

For detailed feature documentation, see [FEATURES.md](FEATURES.md)

## 🛠️ Technology Stack

- **Frontend**: HTML, CSS, JavaScript
- **Backend**: Django 6.0
- **Database**: SQLite (default) / PostgreSQL / MySQL
- **AI/ML Libraries**: 
  - TextBlob - Sentiment Analysis
  - NLTK - Natural Language Processing
  - scikit-learn - Machine Learning
- **Data Processing**: NumPy, Pandas

## 📦 Prerequisites

Before you begin, ensure you have the following installed:

- Python 3.8 or higher
- pip (Python package manager)
- Git
- Virtual environment tool (venv or virtualenv)

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/alhaannn/Public-Policy-Impact-Analysis-and-Citizen-Feedback.git
cd Public-Policy-Impact-Analysis-and-Citizen-Feedback
```

### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download NLTK Data

After installing dependencies, download required NLTK data:

```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet')"
```

## ⚙️ Configuration

### 1. Environment Variables

Create a `.env` file in the project root directory by copying the example file:

```bash
cp .env.example .env
```

### 2. Configure Your Credentials

Open the `.env` file and update the following variables:

#### **Required Configuration**

```env
# Django Secret Key
SECRET_KEY=your-unique-secret-key-here
```

**How to generate a SECRET_KEY:**

**Option 1 - Using Python:**
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

**Option 2 - Using Online Generator:**
- Visit: https://djecrety.ir/
- Copy the generated key

#### **Optional Configuration**

```env
# Debug Mode (Set to False in production)
DEBUG=True

# Allowed Hosts (comma-separated, required for production)
ALLOWED_HOSTS=localhost,127.0.0.1,yourdomain.com
```

### 3. Database Setup

Run migrations to create database schema:

```bash
python manage.py migrate
```

### 4. Create Superuser (Admin)

Create an admin account to access the Django admin panel:

```bash
python manage.py createsuperuser
```

Follow the prompts to set:
- Username
- Email address
- Password

### 5. Load Demo Data (Optional)

To populate the database with sample policies and feedback for testing:

```bash
python manage.py load_demo_data
```

## 🎯 Usage

### Running the Development Server

Start the Django development server:

```bash
python manage.py runserver
```

The application will be available at: **http://localhost:8000**

### Accessing Different Sections

- **Home Page**: `http://localhost:8000/`
- **Policy List**: `http://localhost:8000/policies/`
- **Dashboard**: `http://localhost:8000/dashboard/`
- **Admin Panel**: `http://localhost:8000/admin/`

### Key Workflows

#### 1. Creating a New Policy

1. Navigate to **Policies** → **Create New Policy**
2. Fill in policy details (title, description, category, objectives, etc.)
3. Set implementation date and status
4. Click **Submit**

#### 2. Submitting Feedback

1. Browse to a policy detail page
2. Scroll to the feedback form
3. Enter your name, email (optional), rating, and feedback text
4. Select feedback type (Survey/Forum/Grievance)
5. Submit - AI will automatically analyze sentiment and extract topics

#### 3. Viewing Analytics

1. Go to **Dashboard** → **Main Dashboard**
2. View overall statistics, top/bottom performing policies
3. Explore sentiment distribution and category breakdowns
4. Click on individual policies to view detailed analytics

#### 4. Generating Reports

1. Open a policy detail page
2. Click **Generate Report**
3. View comprehensive evaluation report with:
   - Impact score breakdown
   - Sentiment analysis
   - Topic distribution
   - Recommendations

## 📁 Project Structure

```
Public-Policy-Impact-Analysis-and-Citizen-Feedback/
├── policies/                    # Main Django app
│   ├── management/
│   │   └── commands/
│   │       └── load_demo_data.py
│   ├── migrations/
│   ├── static/                  # CSS/JS files
│   ├── templates/               # HTML templates
│   ├── utils/                   # AI/ML utilities
│   │   ├── sentiment_analyzer.py
│   │   ├── topic_extractor.py
│   │   ├── impact_calculator.py
│   │   ├── report_generator.py
│   │   └── time_series_aggregator.py
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── policy_platform/             # Django project settings
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── .env.example                 # Environment variables template
├── .gitignore
├── db.sqlite3                   # Database (not tracked in Git)
├── manage.py
├── requirements.txt
├── README.md
└── FEATURES.md
```

## 🔧 Troubleshooting

### Common Issues

**Issue: `ModuleNotFoundError: No module named 'dotenv'`**
```bash
pip install python-dotenv
```

**Issue: `ImproperlyConfigured: SECRET_KEY missing`**
- Ensure `.env` file exists in the project root
- Verify `SECRET_KEY` is set in `.env`
- Check there are no syntax errors in `.env`

**Issue: Migration errors**
```bash
# Delete db.sqlite3 and migrations
python manage.py flush
python manage.py migrate
```

**Issue: NLTK data missing**
```bash
python -m nltk.downloader punkt stopwords wordnet
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- **Your Name** - Initial work

## 🙏 Acknowledgments

- Django framework for robust backend development
- TextBlob and NLTK for NLP capabilities
- scikit-learn for machine learning functionalities
- All contributors who help improve this project

## 📞 Support

For questions or support, please:
- Open an issue on GitHub
- Contact: your-email@example.com

---

**⭐ If you find this project useful, please consider giving it a star!**
