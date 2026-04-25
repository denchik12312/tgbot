# Telegram Manicure Salon Bot

Production-ready Telegram bot for manicure salon management with booking system, design gallery, price management, and admin panel.

## Features

### User Features
- Design gallery with pagination
- Price list display
- Booking flow with FSM (Finite State Machine)
- Phone number validation and normalization
- Photo attachments (single and batch uploads)
- Appointment confirmation/cancellation
- Automatic appointment reminders

### Admin Features
- Admin panel in Telegram
- Price management (dynamic updates)
- Design gallery management
- Application viewing and management
- Appointment scheduling
- Statistics dashboard
- Broadcast messaging to all clients
- Real-time notifications

## Tech Stack

- Python 3.12+
- aiogram 3.x (Telegram Bot Framework)
- PostgreSQL (Database)
- Redis (FSM storage and caching)
- SQLAlchemy 2.0 (Async ORM)
- APScheduler (Background tasks)
- Docker & Docker Compose

## Project Structure

```
telegram-manicure-bot/
├── bot/                      # Main application code
│   ├── config.py            # Configuration management
│   ├── database.py          # Database connection
│   ├── main.py              # Application entry point
│   ├── models/              # SQLAlchemy models
│   ├── repositories/        # Data access layer
│   ├── services/            # Business logic layer
│   ├── handlers/            # Telegram handlers
│   │   ├── user/           # User-facing handlers
│   │   └── admin/          # Admin handlers
│   ├── middlewares/         # Middleware components
│   ├── keyboards/           # Telegram keyboards
│   ├── states/              # FSM states
│   └── utils/               # Utility functions
├── Dockerfile               # Docker configuration
├── docker-compose.yml       # Docker Compose setup
├── pyproject.toml          # Poetry dependencies
└── .env.example            # Environment variables template
```

## Setup Instructions

### Prerequisites
- Docker and Docker Compose installed
- Telegram Bot Token (get from @BotFather)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd telegram-manicure-bot
```

2. Create environment file:
```bash
cp .env.example .env
```

3. Edit `.env` file and fill in required values:
   - `BOT_TOKEN` - Your Telegram bot token from @BotFather
   - `ADMIN_IDS` - Comma-separated list of admin Telegram IDs
   - `POSTGRES_PASSWORD` - Secure database password
   - `SALON_ADDRESS` - Your salon address
   - `WEBHOOK_URL` - Your domain (for production)

4. Start the application:
```bash
docker-compose up -d
```

5. View logs:
```bash
docker-compose logs -f bot
```

### Development Mode

Development mode uses long polling and hot reload:

```bash
# Set APP_ENV=development in .env
docker-compose up
```

### Production Mode

Production mode uses webhooks:

```bash
# Set APP_ENV=production in .env
# Set WEBHOOK_URL to your domain
docker-compose up -d
```

## Database Migrations

The bot automatically creates all necessary tables on startup.

## Usage

### User Commands
- `/start` - Start the bot and show main menu

### User Menu Buttons
- **Дизайн** - Browse design gallery
- **Цены** - View current prices
- **Записаться** - Start booking flow

### Admin Commands
Admin users (defined in `ADMIN_IDS`) see additional menu:
- **Статистика** - View statistics
- **Все заявки** - View all applications
- **Изменить цены** - Update prices
- **Управление дизайнами** - Manage designs
- **Рассылка** - Send broadcast messages

### Admin Actions

#### Update Prices
Send a message in format: `service_name: price`
Example: `френч: 2300`

#### Add Designs
Send photo(s) directly to the bot (single or media group)

#### Schedule Appointments
Click "Назначить дату" on an application
Format: `DD.MM.YYYY:HH:MM`
Example: `25.06.2026:18:30`

## Architecture

The project follows clean architecture principles:

- **Models**: Database entities (SQLAlchemy ORM)
- **Repositories**: Data access layer (CRUD operations)
- **Services**: Business logic layer
- **Handlers**: Telegram bot handlers (user interaction)
- **Middlewares**: Request processing pipeline
- **States**: FSM state management
- **Keyboards**: Reply and inline keyboards

## Key Features Implementation

### Phone Validation
Supports multiple formats:
- `89991234567`
- `+79991234567`
- `8 (999) 123-45-67`
- Telegram contact sharing

Normalized to: `+7(xxx)xxx-xx-xx`

### Booking Flow
1. User clicks "Записаться"
2. Bot asks for name
3. Bot asks for phone
4. Bot asks for comment and photos
5. User can attach multiple photos
6. Confirmation screen
7. Admin receives notification

### Appointment Scheduling
1. Admin clicks "Назначить дату"
2. Admin enters date/time
3. Client receives proposal
4. Client confirms or declines
5. Automatic reminders sent (24h and 2h before)

### Broadcast System
- Supports text, photos, and media groups
- Rate limiting to avoid Telegram restrictions
- Success/failure logging

## Monitoring

View application logs:
```bash
docker-compose logs -f bot
```

View database:
```bash
docker-compose exec postgres psql -U manicure_user -d manicure_bot
```

View Redis:
```bash
docker-compose exec redis redis-cli
```

## Stopping the Bot

```bash
docker-compose down
```

To remove all data:
```bash
docker-compose down -v
```

## Support

For issues and questions, please contact the development team.

## License

Proprietary - All rights reserved
