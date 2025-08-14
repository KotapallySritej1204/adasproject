# ADAS Tire Pressure & Stability Monitoring System

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Django](https://img.shields.io/badge/Django-4.2+-green.svg)](https://www.djangoproject.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A comprehensive Django-based monitoring system for vehicle tire pressure and wheel stability, featuring real-time ESP (Electronic Stability Program) alerts and tire pressure monitoring with a modern web interface.

## 🚗 Features

### Core Monitoring
- **Tire Pressure Monitoring**: Real-time tracking of all four tire pressures (PSI)
- **Wheel Speed Monitoring**: Individual wheel speed tracking (km/h)
- **ESP Alert Detection**: Automatic slip detection across axles and sides
- **Pressure Alert System**: Multi-level pressure warnings (low, high, critical)
- **Validation System**: Comprehensive input validation and error handling

### Web Interface
- **Real-time Status Display**: Live monitoring dashboard with colorful UI
- **Vehicle Fleet Management**: Support for multiple vehicles
- **Interactive Charts**: Visual representation of pressure and speed data
- **Alert Visualization**: Color-coded alert system with status indicators
- **Responsive Design**: Mobile-friendly interface

### API Integration
- **RESTful API**: JSON endpoints for data ingestion and retrieval
- **Telemetry Ingestion**: POST endpoint for real-time data updates
- **Status Retrieval**: GET endpoint for latest vehicle status
- **Fleet Overview**: Comprehensive fleet status API

### Database & Admin
- **Django ORM**: Robust data persistence with SQLite/PostgreSQL support
- **Admin Interface**: Web-based data management and monitoring
- **Historical Data**: Complete telemetry history and analysis
- **Data Export**: JSON export capabilities

## 🏗️ Architecture

```
adasproject/
├── adasproject/
│   ├── tire_monitoring_system.py  # Core monitoring logic
│   ├── settings.py                # Django configuration
│   ├── urls.py                    # Main URL routing
│   └── wsgi.py                    # WSGI application
├── monitoring/
│   ├── models.py                  # Database models
│   ├── views.py                   # Web views and API endpoints
│   ├── admin.py                   # Admin interface
│   ├── tests.py                   # Unit tests
│   └── urls.py                    # App URL routing
├── templates/
│   └── monitoring/
│       ├── status.html            # Main status page
│       └── overview.html          # Fleet overview page
└── manage.py                      # Django management script
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd adasproject
   ```

2. **Install dependencies**
   ```bash
   pip install django
   ```

3. **Run database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Create a superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

5. **Start the development server**
   ```bash
   python manage.py runserver
   ```

6. **Access the application**
   - Main interface: http://localhost:8000/
   - Admin interface: http://localhost:8000/admin/
   - Fleet overview: http://localhost:8000/vehicles/

## 📖 Usage

### Web Interface

#### Main Status Page
- **URL**: `http://localhost:8000/`
- **Features**:
  - Real-time tire pressure and wheel speed display
  - Vehicle selection dropdown
  - Color-coded alert indicators
  - Interactive pressure gauges
  - ESP stability alerts

#### Fleet Overview
- **URL**: `http://localhost:8000/vehicles/`
- **Features**:
  - Complete fleet status overview
  - Latest telemetry for all vehicles
  - Alert summary across fleet
  - JSON export capability

### API Endpoints

#### Ingest Telemetry Data
```bash
POST /api/telemetry/ingest
Content-Type: application/json

{
  "vehicle_id": "VEH001",
  "pressures": {
    "front_left": 32.5,
    "front_right": 31.8,
    "rear_left": 33.2,
    "rear_right": 32.9
  },
  "wheel_speeds": {
    "front_left": 65.0,
    "front_right": 64.8,
    "rear_left": 65.2,
    "rear_right": 65.1
  }
}
```

#### Get Latest Status
```bash
GET /api/telemetry/latest?vehicle=VEH001
```

#### Fleet Status
```bash
GET /vehicles/?format=json
```

### Query Parameters

#### Status Page Parameters
- `vehicle`: Vehicle ID to display
- `speeds`: Comma-separated wheel speeds (fl,fr,rl,rr)
- `pressures`: Comma-separated tire pressures (fl,fr,rl,rr)
- `format=json`: Return JSON instead of HTML
- `save=1`: Persist current status to database

**Example**:
```
http://localhost:8000/?vehicle=DEMO-VEH-001&speeds=60,58,62,59&pressures=32,30,34,31
```

## 🔧 Configuration

### Tire Pressure Thresholds
```python
# In adasproject/tire_monitoring_system.py
MIN_TIRE_PRESSURE = 20.0      # Minimum safe pressure (PSI)
MAX_TIRE_PRESSURE = 50.0      # Maximum safe pressure (PSI)
NORMAL_PRESSURE_MIN = 28.0    # Normal range minimum (PSI)
NORMAL_PRESSURE_MAX = 35.0    # Normal range maximum (PSI)
```

### Wheel Speed Thresholds
```python
WHEEL_SPEED_MISMATCH_THRESHOLD = 5.0  # Slip detection threshold (km/h)
MAX_WHEEL_SPEED = 200.0               # Maximum realistic speed (km/h)
```

### Django Settings
Key settings in `adasproject/settings.py`:
- `INSTALLED_APPS`: Includes 'monitoring' app
- `TEMPLATES`: Configured for project-level templates
- `DATABASES`: SQLite by default (configurable for production)

## 🧪 Testing

### Run All Tests
```bash
python manage.py test
```

### Run Specific Test Module
```bash
python manage.py test monitoring.tests
```

### Test Coverage
The test suite covers:
- ✅ Monitor initialization and validation
- ✅ Tire pressure updates and alerts
- ✅ Wheel speed updates and ESP detection
- ✅ Error handling and edge cases
- ✅ Display formatting and output

## 📊 Database Schema

### Vehicle Model
```python
class Vehicle(models.Model):
    vehicle_id = models.CharField(max_length=64, unique=True)
```

### Telemetry Model
```python
class Telemetry(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Tire pressures (PSI)
    front_left_pressure = models.FloatField()
    front_right_pressure = models.FloatField()
    rear_left_pressure = models.FloatField()
    rear_right_pressure = models.FloatField()
    
    # Wheel speeds (km/h)
    front_left_speed = models.FloatField()
    front_right_speed = models.FloatField()
    rear_left_speed = models.FloatField()
    rear_right_speed = models.FloatField()
```

## 🎨 UI Features

### Color Scheme
- **Green**: Normal conditions ✅
- **Orange**: Warning conditions ⚠️
- **Blue**: High pressure conditions 🔵
- **Red**: Critical conditions 🚨

### Interactive Elements
- **Hover Effects**: Enhanced visual feedback
- **Gradient Backgrounds**: Modern aesthetic design
- **Responsive Layout**: Mobile-friendly interface
- **Dynamic Updates**: Real-time data refresh

## 🔒 Security Considerations

### Input Validation
- All pressure and speed inputs are validated
- Negative values are rejected
- Values exceeding safe thresholds are flagged
- SQL injection protection via Django ORM

### API Security
- HTTP method restrictions on endpoints
- JSON validation for API inputs
- Error handling without information disclosure

## 🚀 Deployment

### Production Setup
1. **Configure database** (PostgreSQL recommended)
2. **Set DEBUG=False** in settings
3. **Configure static files**
4. **Set up web server** (nginx + gunicorn)
5. **Configure environment variables**

### Environment Variables
```bash
export DJANGO_SETTINGS_MODULE=adasproject.settings
export SECRET_KEY=your-secret-key
export DATABASE_URL=postgresql://user:pass@localhost/dbname
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- **ADAS Project Team** - Initial work

## 🙏 Acknowledgments

- Django framework and community
- Python testing community
- Automotive safety standards

## 📞 Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the test cases for usage examples

---

**Note**: This system is designed for educational and demonstration purposes. For production use in real vehicles, additional safety measures and certifications may be required.
