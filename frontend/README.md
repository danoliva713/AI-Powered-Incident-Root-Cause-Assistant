# RCA Copilot Frontend

A modern, responsive React-based frontend for the AI-Powered Incident Root Cause Assistant.

## Features

- **Dashboard**: Overview of incident statistics and trends
- **Incident Management**: List, view, and analyze incidents
- **Root Cause Analysis**: AI-powered analysis with timeline, metrics, and hypotheses
- **Postmortem Editor**: Markdown-based postmortem documentation
- **Settings**: Configure observability providers and AI settings

## Tech Stack

- **React 18** with TypeScript
- **React Router** for navigation
- **Tailwind CSS** for styling
- **Framer Motion** for animations
- **Recharts** for data visualization
- **Axios** for API communication
- **Vite** for build tooling

## Getting Started

### Prerequisites

- Node.js 18+ and npm/yarn
- Backend API running on `http://localhost:8000` (or configure `VITE_API_URL`)

### Installation

1. Install dependencies:
```bash
npm install
```

2. Create environment file:
```bash
cp .env.example .env
```

3. Configure environment variables (optional):
```bash
# .env
VITE_API_URL=http://localhost:8000
```

### Development

Start the development server:
```bash
npm run dev
```

The application will be available at `http://localhost:5173`

### Building for Production

Build the application:
```bash
npm run build
```

Preview the production build:
```bash
npm run preview
```

### Linting

Run ESLint:
```bash
npm run lint
```

## Project Structure

```
src/
├── components/
│   ├── common/           # Reusable components (Layout, Navbar, Loading)
│   ├── Dashboard/        # Dashboard components
│   ├── Incidents/        # Incident-related components
│   ├── Postmortem/       # Postmortem editor
│   └── Settings/         # Settings page
├── lib/
│   ├── api.ts           # API client and endpoints
│   └── types.ts         # TypeScript type definitions
├── styles/
│   └── index.css        # Global styles and Tailwind imports
├── App.tsx              # Main app component with routing
└── main.tsx             # React entry point
```

## API Integration

The frontend communicates with the backend API using Axios. All API calls are defined in `/src/lib/api.ts` and organized by domain:

- `incidentsApi` - Incident management
- `dashboardApi` - Dashboard statistics
- `postmortemApi` - Postmortem management
- `settingsApi` - Configuration settings
- `healthApi` - Health checks

## Key Components

### Dashboard
- **Dashboard.tsx**: Main dashboard view with stats and recent incidents
- **IncidentStats.tsx**: Stat cards showing key metrics
- **IncidentChart.tsx**: Charts showing incident trends over time

### Incidents
- **IncidentsList.tsx**: Filterable list of all incidents
- **IncidentDetail.tsx**: Detailed incident view with analysis tabs
- **Timeline.tsx**: Animated timeline of incident events
- **MetricsPanel.tsx**: Metrics visualization with anomaly detection
- **HypothesesPanel.tsx**: Root cause hypotheses with evidence

### Other
- **PostmortemEditor.tsx**: Markdown editor for postmortems
- **Settings.tsx**: Configuration for observability providers and AI settings

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_API_URL` | Backend API base URL | `http://localhost:8000` |

## Customization

### Styling

The app uses Tailwind CSS with custom utility classes defined in `src/styles/index.css`:
- `.btn-primary` - Primary button style
- `.btn-secondary` - Secondary button style
- `.card` - Card container style

### Theme Colors

Tailwind color palette is used throughout:
- Blue (#3b82f6) - Primary actions
- Red (#ef4444) - Critical/errors
- Orange (#f97316) - High severity
- Yellow (#eab308) - Medium severity
- Green (#10b981) - Success/resolved

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)

## License

MIT
