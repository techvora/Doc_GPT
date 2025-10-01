# Smarty AI Assistant UI

A clean, modern React-based UI for the Smarty AI Assistant with Tailwind CSS styling.

## Features

- 🎨 **Beautiful Design**: Light theme with blue/indigo gradients
- 📱 **Responsive**: Works perfectly on desktop and mobile
- ⚙️ **Mode Selection**: Switch between Query Docs, Search in Docs, and LLM Chat
- 📁 **File Upload**: Upload documents for AI processing
- 💬 **Chat Interface**: Interactive messaging with AI
- 🎯 **Welcome Screen**: Quick-start suggestions
- ⏳ **Animations**: Smooth transitions and typing indicators

## Quick Start

1. **Start the server**:
   ```bash
   cd frontend/public
   python3 -m http.server 3000
   ```

2. **Open in browser**:
   ```
   http://localhost:3000/smarty-ui.html
   ```

## File Structure

```
frontend/
├── public/
│   └── smarty-ui.html    # Complete UI implementation
└── README.md             # This file
```

## Technology Stack

- **React 17**: Frontend framework
- **Tailwind CSS**: Styling and responsive design
- **Babel**: JavaScript transpilation
- **Pure HTML**: No build process required

## Customization

The UI is contained in a single HTML file (`smarty-ui.html`) making it easy to:
- Modify colors and styling
- Add new features
- Integrate with backend APIs
- Deploy anywhere

## Backend Integration

To connect with your SmartyDoc backend:
1. Replace the simulated AI responses in the `handleSendMessage` function
2. Add API calls to your backend endpoints
3. Update the file upload functionality to process documents

Your UI is ready to use! 🚀
