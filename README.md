# Menlo Ventures Website

A modern, responsive website for Menlo Ventures - a leading early-stage venture capital firm.

## Overview

This website showcases Menlo Ventures' portfolio, mission, and investment focus. Built with clean HTML, CSS, and JavaScript, it provides a professional and engaging user experience.

## Features

- **Responsive Design**: Fully responsive layout that works seamlessly across desktop, tablet, and mobile devices
- **Modern UI/UX**: Clean, professional design with smooth animations and transitions
- **Interactive Elements**:
  - Animated statistics counter
  - Smooth scrolling navigation
  - Mobile-friendly hamburger menu
  - Parallax effects
  - Intersection Observer animations
- **Portfolio Showcase**: Highlighting notable investments including Anthropic, Uber, Roku, and more
- **Contact Form**: Easy-to-use contact form for potential partnerships

## Sections

1. **Hero Section**: Eye-catching introduction with key statistics
2. **About**: Information about Menlo Ventures' history and investment focus
3. **Portfolio**: Showcase of notable portfolio companies
4. **Team**: Overview of the investment team
5. **Contact**: Contact form and office information

## Technology Stack

- **HTML5**: Semantic markup for better accessibility and SEO
- **CSS3**: Modern styling with CSS Grid, Flexbox, and animations
- **Vanilla JavaScript**: Interactive features without framework dependencies
- **Google Fonts**: Inter font family for clean typography

## File Structure

```
.
├── index.html          # Main HTML file
├── styles.css          # CSS styles and responsive design
├── script.js           # JavaScript for interactivity
└── README.md           # This file
```

## Getting Started

### Prerequisites

- A modern web browser (Chrome, Firefox, Safari, Edge)
- Optional: A local web server for development

### Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd menlo-ventures-website
   ```

2. Open the website:
   - **Option 1**: Simply open `index.html` in your web browser
   - **Option 2**: Use a local development server:
     ```bash
     # Using Python 3
     python -m http.server 8000

     # Using Node.js http-server
     npx http-server
     ```

3. Visit `http://localhost:8000` in your browser (if using a local server)

## Customization

### Colors

The color scheme is defined using CSS custom properties in `styles.css`:

```css
:root {
    --primary-color: #1a1a2e;
    --secondary-color: #16213e;
    --accent-color: #0f3460;
    --highlight-color: #e94560;
    --light-bg: #f8f9fa;
    --text-dark: #2c3e50;
    --text-light: #ecf0f1;
}
```

Modify these values to change the color scheme.

### Content

- Portfolio companies can be added/modified in the `#portfolio` section of `index.html`
- Statistics can be updated in the `.hero-stats` section
- Contact information can be modified in the `#contact` section

### Form Integration

The contact form currently logs submissions to the console. To integrate with a backend:

1. Open `script.js`
2. Find the `contactForm.addEventListener('submit', ...)` function
3. Replace the console.log with an API call to your backend:

```javascript
// Example using fetch API
fetch('/api/contact', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({ name, email, company, message })
})
.then(response => response.json())
.then(data => console.log('Success:', data))
.catch((error) => console.error('Error:', error));
```

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Performance

The website is optimized for performance:
- Minimal dependencies (no heavy frameworks)
- Efficient CSS animations using transforms
- Lazy loading for animations using Intersection Observer
- Optimized file sizes

## License

Copyright © 2024 Menlo Ventures. All rights reserved.

## Contact

For questions or feedback about this website, please contact:
- Email: info@menlovc.com
- Website: [menlovc.com](https://menlovc.com)

## Acknowledgments

- Font: [Inter](https://fonts.google.com/specimen/Inter) by Google Fonts
- Information sourced from Menlo Ventures' public profiles and portfolio data
