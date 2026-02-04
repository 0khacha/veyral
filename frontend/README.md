# Viral Video Optimizer - Frontend

React + Vite frontend for the Viral Video Optimizer platform.

## Features

- 🔐 User authentication (register/login)
- 📹 Video upload with progress tracking
- 📊 Analysis results visualization
- 🎨 Modern UI with TailwindCSS
- 📱 Responsive design

## Quick Start

### Install Dependencies

```bash
npm install
```

### Run Development Server

```bash
npm run dev
```

Frontend will be available at: http://localhost:5173

### Build for Production

```bash
npm run build
```

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   └── ScoreCard.jsx       # Reusable score display
│   ├── contexts/
│   │   └── AuthContext.jsx     # Authentication state
│   ├── pages/
│   │   ├── Landing.jsx         # Landing page
│   │   ├── Login.jsx           # Login page
│   │   ├── Register.jsx        # Registration page
│   │   ├── Dashboard.jsx       # Main dashboard
│   │   └── VideoAnalysis.jsx   # Analysis results
│   ├── services/
│   │   └── api.js              # API client
│   ├── App.jsx                 # Main app component
│   ├── main.jsx                # Entry point
│   └── index.css               # Global styles
├── index.html
├── package.json
├── vite.config.js
└── tailwind.config.js
```

## Environment Variables

Create `.env` file:

```
VITE_API_URL=http://localhost:8000
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## Tech Stack

- **React 18** - UI library
- **Vite** - Build tool
- **React Router** - Routing
- **Axios** - HTTP client
- **TailwindCSS** - Styling
- **Lucide React** - Icons

## API Integration

The frontend connects to the FastAPI backend at `http://localhost:8000`.

All API calls are handled through `src/services/api.js` with:
- Automatic JWT token management
- Token refresh on expiration
- Error handling

## Authentication Flow

1. User registers/logs in
2. JWT tokens stored in localStorage
3. Tokens automatically attached to requests
4. Auto-refresh on token expiration
5. Redirect to login on auth failure

## Deployment

### Vercel (Recommended)

```bash
npm run build
vercel --prod
```

### Netlify

```bash
npm run build
netlify deploy --prod --dir=dist
```

### Environment Variables for Production

Set in your hosting platform:
- `VITE_API_URL` - Your production API URL

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)

## Development Tips

- Hot reload is enabled by default
- API proxy configured in `vite.config.js`
- TailwindCSS purges unused styles in production
- Use React DevTools for debugging

## Troubleshooting

### "Cannot connect to API"
- Ensure backend is running on port 8000
- Check CORS settings in backend

### "Module not found"
- Run `npm install`
- Delete `node_modules` and reinstall

### Styling issues
- Run `npm run build` to see production styles
- Check TailwindCSS configuration

## Next Steps

- [ ] Add loading skeletons
- [ ] Implement video player
- [ ] Add batch upload
- [ ] Create comparison view
- [ ] Add dark mode
- [ ] Implement analytics dashboard
