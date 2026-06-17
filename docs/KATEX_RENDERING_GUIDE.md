# KaTeX Rendering Guide: Complete Documentation

## Table of Contents
1. [Introduction to KaTeX](#introduction-to-katex)
2. [How KaTeX Works](#how-katex-works)
3. [The Problem We Faced](#the-problem-we-faced)
4. [Root Causes Analysis](#root-causes-analysis)
5. [The Fixes Applied](#the-fixes-applied)
6. [Implementation Details](#implementation-details)
7. [Best Practices](#best-practices)
8. [Styling Guidelines](#styling-guidelines)
9. [Animation Considerations](#animation-considerations)
10. [What Can and Cannot Be Modified](#what-can-and-cannot-be-modified)
11. [Performance Optimization](#performance-optimization)
12. [Troubleshooting Guide](#troubleshooting-guide)

---

## Introduction to KaTeX

### What is KaTeX?

**KaTeX** (Khan Academy TeX) is a fast, self-contained JavaScript library for rendering mathematical notation on the web. It's designed to be:
- **Fast**: Renders math expressions significantly faster than MathJax
- **Self-contained**: No external dependencies for rendering
- **Server-side capable**: Can render on Node.js
- **High-quality**: Produces crisp, publication-quality typography

### Core Libraries and Dependencies

Our implementation uses the following stack:

```javascript
import ReactMarkdown from "react-markdown";    // Markdown parser for React
import remarkMath from "remark-math";          // Remark plugin for math syntax
import rehypeKatex from "rehype-katex";        // Rehype plugin to render KaTeX
import "katex/dist/katex.min.css";             // KaTeX CSS styles
```

**Library Breakdown:**

1. **react-markdown** (`ReactMarkdown`)
   - Converts Markdown to React components
   - Provides plugin architecture for extensions
   - Version: Check your package.json

2. **remark-math**
   - Parses inline math (`$...$`) and display math (`$$...$$`)
   - Converts math nodes in the Markdown AST
   - Required for math detection

3. **rehype-katex**
   - Takes parsed math nodes and renders them with KaTeX
   - Converts math to HTML/CSS representation
   - Handles both inline and display math

4. **katex/dist/katex.min.css**
   - Essential stylesheet for proper math rendering
   - Contains font definitions, spacing rules, symbol positioning
   - **MUST be imported before any custom styles**

---

## How KaTeX Works

### Rendering Pipeline

```
User Input (Markdown with Math)
    ↓
ReactMarkdown Parser
    ↓
remark-math Plugin (Identifies math syntax)
    ↓
Abstract Syntax Tree (AST) with math nodes
    ↓
rehype-katex Plugin (Renders math)
    ↓
KaTeX Renderer
    ↓
HTML/CSS Output with precise positioning
```

### Internal Rendering Mechanism

KaTeX converts mathematical expressions into a combination of:

1. **HTML Elements**: `<span>`, `<mstyle>`, `<mrow>`, etc.
2. **CSS Classes**: `.katex`, `.katex-display`, `.mord`, `.mbin`, etc.
3. **Inline Styles**: Precise sub-pixel positioning for symbols
4. **Custom Fonts**: Mathematical fonts loaded from katex.min.css

**Example Output Structure:**

```html
<!-- Input: $x^2$ -->
<span class="katex">
  <span class="katex-mathml">...</span>
  <span class="katex-html">
    <span class="base">
      <span class="mord mathnormal">x</span>
      <span class="msupsub">
        <span class="vlist">
          <span style="top:-2.95em;">
            <span class="mord">2</span>
          </span>
        </span>
      </span>
    </span>
  </span>
</span>
```

### Critical Rendering Requirements

KaTeX depends on:
- **Sub-pixel positioning**: Uses fractional pixel values (e.g., `top: -2.95em`)
- **Specific font metrics**: Mathematical symbols require precise font rendering
- **CSS cascading**: Styles must not be overridden by parent containers
- **No transform interference**: GPU-accelerated transforms can round pixels
- **Color inheritance**: Text color should flow naturally through math elements

---

## The Problem We Faced

### Issue 1: Blurred Multi-line Inline Equations

**Symptom:**
- Inline equations like `$f(x) = x^2 + 2x + 1$` appeared blurry when wrapping to multiple lines
- Single-line equations rendered crisp
- Zooming out to fit equation on one line made it render correctly

**Visual Example:**
```
Clear (single line):  f(x) = x^2 + 2x + 1
Blurry (wrapped):     f(x) = x^2 +
                      2x + 1  ← blur visible here
```

### Issue 2: Invisible Math Symbols

**Symptom:**
- Specific inline math like `$x$` and `$[-1, 0)$` rendered as white space
- No text visible, just empty space where math should appear
- Rest of the content rendered normally

**Visual Example:**
```
Expected: For $x$ in $[-1, 0)$:
Actual:   For     in          :
              ↑         ↑
           invisible invisible
```

---

## Root Causes Analysis

### Cause 1: GPU Rasterization with Pixel Rounding

**Location:** `UI/src/components/User/AskDoubtes/utils/ExpandableText.jsx:149-155`

**Problem Code:**
```javascript
<article
  className="prose prose-forum max-w-none"
  style={{
    WebkitFontSmoothing: "antialiased",
    MozOsxFontSmoothing: "grayscale",
    transform: "translateZ(0)",           // ← Forces GPU compositing
    backfaceVisibility: "hidden",         // ← Forces pixel rounding
    willChange: "transform",              // ← Hints GPU acceleration
  }}
>
```

**Why it caused blur:**
- `transform: "translateZ(0)"` forces GPU compositing
- GPU rendering rounds sub-pixel values to integer pixels
- KaTeX's fractional positioning (`top: -2.95em`) gets rounded
- Multi-line equations span multiple GPU layers, compounding rounding errors
- Result: Blurry text due to misaligned symbols

### Cause 2: Opacity Manipulation During Animation

**Location:** `UI/src/components/User/AskDoubtes/utils/ExpandableText.jsx:54-58`

**Problem Code:**
```javascript
if (contentEl) {
  contentEl.style.willChange = "opacity, transform";
  contentEl.style.opacity = "0.9999";      // ← Triggers GPU rasterization
  contentEl.style.backfaceVisibility = "hidden";
}
```

**Why it caused blur:**
- `opacity: "0.9999"` forces the browser to create a separate compositing layer
- Fractional opacity triggers GPU-based rendering
- Combined with `backfaceVisibility: "hidden"`, this double-forces pixel rounding
- Sub-pixel antialiasing is disabled on GPU layers

### Cause 3: Backdrop Blur Filter

**Location:** `UI/tailwind.config.js:82-89`

**Problem Code:**
```javascript
".katex-display, .katex": {
  "backgroundColor": "rgba(209, 213, 219, 0.1)",
  "backdropFilter": "blur(10px)",        // ← Adds blur to already-rounded pixels
  "border": "1px solid rgba(255, 255, 255, 0.2)",
  "boxShadow": "inset 0 1px 1px rgba(255, 255, 255, 0.3)",
}
```

**Why it caused blur:**
- `backdropFilter: "blur(10px)"` applies Gaussian blur to content behind the element
- This blur is applied AFTER the GPU rasterization
- Blurs already-rounded pixels, making math even more illegible
- Performance cost of backdrop-filter forces additional GPU layers

### Cause 4: Transparent Text Fill

**Location:** `UI/tailwind.config.js:28-32` and `75-80`

**Problem Code:**
```javascript
"strong": {
  "background": "linear-gradient(to bottom right, black, gold)",
  "-webkit-background-clip": "text",
  "-webkit-text-fill-color": "transparent",  // ← Makes text transparent
},
"h1, h2, h3, h4, h5, h6": {
  "background": "linear-gradient(to bottom right, black, gold)",
  "-webkit-background-clip": "text",
  "-webkit-text-fill-color": "transparent",
}
```

**Why it caused invisible text:**
- `-webkit-text-fill-color: "transparent"` creates gradient text effect by making text transparent and showing background through it
- KaTeX internally uses `<span>`, `<strong>`, and other HTML elements for math symbols
- These elements inherited the `transparent` text fill from prose styles
- No background gradient on KaTeX elements = invisible text
- CSS specificity caused prose styles to override KaTeX styles

**Inheritance Chain:**
```
.prose-forum strong { -webkit-text-fill-color: transparent; }
    ↓ (CSS cascade)
.katex span (inherits from strong)
    ↓ (result)
Invisible math symbols
```

---

## The Fixes Applied

### Fix 1: Remove GPU-Acceleration Hints from Static Content

**File:** `UI/src/components/User/AskDoubtes/utils/ExpandableText.jsx`

**Before:**
```javascript
<article
  className="prose prose-forum max-w-none"
  style={{
    WebkitFontSmoothing: "antialiased",
    MozOsxFontSmoothing: "grayscale",
    transform: "translateZ(0)",           // ← REMOVED
    backfaceVisibility: "hidden",         // ← REMOVED
    willChange: "transform",              // ← REMOVED
  }}
>
```

**After:**
```javascript
<article
  className="prose prose-forum max-w-none"
  style={{
    WebkitFontSmoothing: "antialiased",    // ✓ Keep for consistent text
    MozOsxFontSmoothing: "grayscale",      // ✓ Keep for consistent text
  }}
>
```

**Impact:**
- ✅ Preserves CPU-based text rendering with sub-pixel antialiasing
- ✅ Allows browser to use fractional pixel positioning
- ✅ Crisp multi-line equations
- ✅ No performance regression (GPU not needed for static text)

### Fix 2: Minimal Animation Hints

**File:** `UI/src/components/User/AskDoubtes/utils/ExpandableText.jsx:50-57`

**Before:**
```javascript
const contentEl = contentRef.current;
if (contentEl) {
  contentEl.style.willChange = "opacity, transform";
  contentEl.style.opacity = "0.9999";
  contentEl.style.backfaceVisibility = "hidden";
}
```

**After:**
```javascript
const contentEl = contentRef.current;
if (contentEl) {
  // Use will-change for height animation only
  contentEl.style.willChange = "max-height";
}
```

**Impact:**
- ✅ Hints browser about height changes only
- ✅ No forced GPU compositing
- ✅ No opacity manipulation
- ✅ Smooth animation maintained
- ✅ Crisp text during animation

### Fix 3: Remove Backdrop Blur and Optimize KaTeX Styles

**File:** `UI/tailwind.config.js:82-103`

**Before:**
```javascript
".katex-display, .katex": {
  "backgroundColor": "rgba(209, 213, 219, 0.1)",
  "backdropFilter": "blur(10px)",        // ← REMOVED
  "border": "1px solid rgba(255, 255, 255, 0.2)",
  "boxShadow": "inset 0 1px 1px rgba(255, 255, 255, 0.3)",
  "borderRadius": "0.25rem",
  "padding": "0.25rem",
},
```

**After:**
```javascript
".katex-display": {
  "backgroundColor": "rgba(209, 213, 219, 0.1)",
  "border": "1px solid rgba(255, 255, 255, 0.2)",
  "boxShadow": "inset 0 1px 1px rgba(255, 255, 255, 0.3)",
  "borderRadius": "0.25rem",
  "padding": "0.5rem",
  "margin": "1rem 0",
  "overflowX": "auto",
  "overflowY": "hidden",
},
".katex": {
  "backgroundColor": "rgba(209, 213, 219, 0.05)",
  "border": "1px solid rgba(209, 213, 219, 0.2)",
  "borderRadius": "0.25rem",
  "padding": "0.125rem 0.25rem",
  "display": "inline-block",
  "verticalAlign": "middle",
  // Preserve sub-pixel rendering
  "textRendering": "optimizeLegibility",
  "-webkit-font-smoothing": "subpixel-antialiased",
  "-moz-osx-font-smoothing": "auto",
},
```

**Impact:**
- ✅ Removed backdrop blur (major performance win)
- ✅ Separated inline vs display math styles
- ✅ Enabled sub-pixel antialiasing explicitly
- ✅ Added `textRendering: "optimizeLegibility"` for crisp text
- ✅ Better visual separation between inline and display math

### Fix 4: Override Prose Gradient Styles for KaTeX

**File 1:** `UI/tailwind.config.js:104-111`

```javascript
// Override prose styles that conflict with KaTeX rendering
".katex, .katex *, .katex-display, .katex-display *": {
  "background": "none !important",
  "-webkit-background-clip": "unset !important",
  "-webkit-text-fill-color": "currentColor !important",
  "textShadow": "none !important",
},
```

**File 2:** `UI/src/index.css:6-16` (Backup layer)

```css
/* KaTeX rendering fix - prevent prose gradient styles from making math invisible */
.katex,
.katex *,
.katex-display,
.katex-display * {
  background: none !important;
  -webkit-background-clip: unset !important;
  -webkit-text-fill-color: currentColor !important;
  background-clip: unset !important;
  text-shadow: none !important;
}
```

**Why Dual-Layer Approach:**
1. **Tailwind config**: Applies within the typography plugin scope
2. **Global CSS**: Ensures override regardless of specificity issues
3. **`!important` flags**: Maximum specificity to override any conflicting styles

**Impact:**
- ✅ All KaTeX elements use visible text color (`currentColor`)
- ✅ No background gradients interfere with math
- ✅ No text shadows blur math symbols
- ✅ Works for both inline and display math
- ✅ Prevents future CSS conflicts

---

## Implementation Details

### File Structure

```
UI/
├── src/
│   ├── components/
│   │   └── User/
│   │       └── AskDoubtes/
│   │           └── utils/
│   │               └── ExpandableText.jsx    # Main component
│   ├── index.css                             # Global KaTeX fixes
│   └── ...
├── tailwind.config.js                        # Typography plugin config
└── package.json
```

### Component Architecture

**ExpandableText.jsx** implements:

1. **Height Measurement System**
```javascript
const measurerRef = useRef(null);  // Hidden element for accurate measurement
const contentRef = useRef(null);   // Visible content element

useLayoutEffect(() => {
  if (contentRef.current) {
    const contentHeight = contentRef.current.scrollHeight;
    setIsLong(contentHeight > collapsedHeight);
  }
}, [text, collapsedHeight]);
```

2. **Smooth Height Animation**
```javascript
// Integer-pixel height animation via requestAnimationFrame
function step(timestamp) {
  if (!startTime) startTime = timestamp;
  const elapsed = timestamp - startTime;
  const progress = Math.min(elapsed / duration, 1);
  const eased = easeInOutQuad(progress);
  const next = Math.round(startHeight + delta * eased);
  setCurrentHeight(next);

  if (progress < 1) {
    rafRef.current = requestAnimationFrame(step);
  }
}
```

3. **Overlay-Based Clipping**
```javascript
// Overlay hides content below currentHeight threshold
<div
  aria-hidden="true"
  style={{
    position: "absolute",
    top: `${currentHeight}px`,
    height: `${Math.max(0, safeHeight - currentHeight)}px`,
    background: "inherit",
    pointerEvents: "none",
    zIndex: 10,
  }}
/>
```

**Why This Architecture:**
- Content remains static (no clipping that could affect KaTeX layout)
- Animation only moves the overlay
- No transform/opacity changes on text
- Preserves sub-pixel rendering throughout

### CSS Strategy

**Import Order (Critical):**
```css
@import 'katex/dist/katex.min.css';    /* 1. KaTeX base styles (FIRST) */
@tailwind base;                        /* 2. Tailwind reset */
@tailwind components;                  /* 3. Tailwind components */
@tailwind utilities;                   /* 4. Tailwind utilities */

/* 5. KaTeX overrides (AFTER Tailwind) */
.katex, .katex * { /* ... */ }
```

**Specificity Ladder:**
```
katex.min.css (base)
    ↓
Tailwind prose plugin
    ↓
Custom prose styles (strong, h1-h6)
    ↓
.katex overrides with !important (wins)
```

---

## Best Practices

### 1. Always Import KaTeX CSS First

**❌ Wrong:**
```javascript
import "katex/dist/katex.min.css";
import "./custom-styles.css";  // This might override KaTeX
```

**✅ Correct:**
```javascript
import "katex/dist/katex.min.css";
// KaTeX overrides should be explicit and intentional
```

**In index.css:**
```css
@import 'katex/dist/katex.min.css';  /* ALWAYS FIRST */
@tailwind base;
@tailwind components;
@tailwind utilities;
/* Your custom styles here */
```

### 2. Never Apply GPU-Accelerated Properties to KaTeX Containers

**❌ Avoid:**
```css
.math-container {
  transform: translateZ(0);
  backface-visibility: hidden;
  will-change: transform;
  filter: blur(1px);
  backdrop-filter: blur(10px);
}
```

**✅ Use:**
```css
.math-container {
  /* Minimal styling */
  padding: 0.5rem;
  background: rgba(0, 0, 0, 0.05);
  border-radius: 0.25rem;
}
```

### 3. Preserve Sub-Pixel Rendering

**✅ Recommended:**
```css
.prose .katex {
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: subpixel-antialiased;
  -moz-osx-font-smoothing: auto;
}
```

### 4. Handle Text Color Inheritance Properly

**❌ Problematic:**
```css
.prose strong {
  -webkit-text-fill-color: transparent;
  background: linear-gradient(...);
  -webkit-background-clip: text;
}
/* KaTeX can inherit this! */
```

**✅ Solution:**
```css
.prose strong {
  /* Your gradient styles */
}

/* Explicit override */
.katex, .katex * {
  -webkit-text-fill-color: currentColor !important;
  background: none !important;
}
```

### 5. Test Math Rendering at Different Zoom Levels

```javascript
// Good test cases:
const testCases = [
  "$x^2 + y^2 = r^2$",                    // Simple inline
  "$\\frac{a}{b} + \\frac{c}{d}$",        // Fractions
  "$\\sum_{i=0}^n x_i$",                  // Subscripts/superscripts
  "$\\int_0^\\infty e^{-x} dx$",          // Integrals
  "$[-1, 0)$",                            // Brackets (test case from issue)
  "$$\\begin{matrix}a&b\\\\c&d\\end{matrix}$$"  // Matrices
];
```

Test at:
- 100% zoom (normal)
- 50% zoom (zoomed out)
- 150% zoom (zoomed in)
- On different browsers: Chrome, Firefox, Safari
- On mobile devices

### 6. Use Semantic HTML with KaTeX

**✅ Good Structure:**
```jsx
<article className="prose">
  <p>The equation <span className="katex">$f(x) = x^2$</span> represents...</p>
  <div className="katex-display">$$E = mc^2$$</div>
</article>
```

### 7. Handle Overflow for Long Equations

```css
.katex-display {
  overflow-x: auto;
  overflow-y: hidden;
  max-width: 100%;
}
```

### 8. Optimize Re-renders

```jsx
// Memoize ReactMarkdown to prevent unnecessary re-renders
const MemoizedMarkdown = React.memo(({ text }) => (
  <ReactMarkdown
    children={text}
    remarkPlugins={[remarkMath]}
    rehypePlugins={[rehypeKatex]}
  />
));
```

---

## Styling Guidelines

### What You CAN Style Safely

#### ✅ Background Colors
```css
.katex {
  background-color: rgba(209, 213, 219, 0.05);
}
.katex-display {
  background-color: rgba(209, 213, 219, 0.1);
}
```

#### ✅ Borders and Border Radius
```css
.katex {
  border: 1px solid rgba(209, 213, 219, 0.2);
  border-radius: 0.25rem;
}
```

#### ✅ Padding and Margin
```css
.katex {
  padding: 0.125rem 0.25rem;
}
.katex-display {
  padding: 0.5rem;
  margin: 1rem 0;
}
```

#### ✅ Box Shadow (Subtle)
```css
.katex {
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}
```

#### ✅ Display Properties
```css
.katex {
  display: inline-block;
  vertical-align: middle;
}
```

### What You CANNOT Style Without Breaking Rendering

#### ❌ Transform Properties
```css
/* DON'T */
.katex {
  transform: translateZ(0);        /* Breaks sub-pixel positioning */
  transform: scale(1.1);           /* Distorts math proportions */
  backface-visibility: hidden;     /* Forces pixel rounding */
}
```

#### ❌ Opacity Tricks
```css
/* DON'T */
.katex {
  opacity: 0.9999;                 /* Triggers GPU compositing */
  filter: opacity(0.99);           /* Same issue */
}
```

#### ❌ Blur Filters
```css
/* DON'T */
.katex {
  filter: blur(0.5px);             /* Blurs math symbols */
  backdrop-filter: blur(5px);      /* Blurs background AND text */
}
```

#### ❌ Font Properties
```css
/* DON'T */
.katex {
  font-family: 'Arial';            /* Breaks math symbols */
  font-size: 1.5em;                /* Use KaTeX sizing instead */
  letter-spacing: 0.1em;           /* Breaks symbol alignment */
}
```

#### ❌ Line Height (On Container)
```css
/* DON'T */
.math-container {
  line-height: 2;                  /* Can clip tall symbols */
}
```

#### ❌ Text Properties That Affect Color
```css
/* DON'T */
.katex {
  -webkit-text-fill-color: transparent;  /* Makes math invisible */
  -webkit-background-clip: text;         /* Breaks text rendering */
  text-shadow: 2px 2px 4px rgba(0,0,0,0.5);  /* Blurs symbols */
}
```

### Recommended KaTeX Styling Pattern

```css
/* Base styling - safe properties only */
.katex {
  /* Layout */
  display: inline-block;
  vertical-align: middle;

  /* Spacing */
  padding: 0.125rem 0.25rem;
  margin: 0 0.125rem;

  /* Visual decoration */
  background-color: rgba(209, 213, 219, 0.05);
  border: 1px solid rgba(209, 213, 219, 0.2);
  border-radius: 0.25rem;

  /* Sub-pixel rendering (important) */
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: subpixel-antialiased;
  -moz-osx-font-smoothing: auto;
}

.katex-display {
  /* Layout */
  display: block;
  margin: 1rem 0;
  padding: 0.5rem;

  /* Handle long equations */
  overflow-x: auto;
  overflow-y: hidden;

  /* Visual decoration */
  background-color: rgba(209, 213, 219, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 0.5rem;
  box-shadow: inset 0 1px 1px rgba(255, 255, 255, 0.3);
}

/* Prevent prose styles from interfering */
.katex *,
.katex-display * {
  background: none !important;
  -webkit-text-fill-color: currentColor !important;
  text-shadow: none !important;
}
```

---

## Animation Considerations

### Safe Animations

#### ✅ Height Animation
```javascript
// Animating container height (ExpandableText pattern)
element.style.maxHeight = `${currentHeight}px`;
```

#### ✅ Opacity Fade (On Container, Not Text)
```css
.math-container {
  opacity: 0;
  animation: fadeIn 300ms ease-in-out forwards;
}

@keyframes fadeIn {
  to { opacity: 1; }
}
```

#### ✅ Slide Transitions (Container Level)
```css
.math-container {
  transform: translateY(20px);
  animation: slideUp 300ms ease-out forwards;
}

@keyframes slideUp {
  to { transform: translateY(0); }
}
```

### Unsafe Animations

#### ❌ Scale Transforms on KaTeX Elements
```css
/* DON'T */
.katex {
  animation: scaleUp 300ms ease-out;
}

@keyframes scaleUp {
  from { transform: scale(0.8); }  /* Distorts math */
  to { transform: scale(1); }
}
```

#### ❌ Rotation
```css
/* DON'T */
.katex {
  animation: rotate 1s infinite;
}

@keyframes rotate {
  to { transform: rotate(360deg); }  /* Blurs during rotation */
}
```

#### ❌ Blur Animation
```css
/* DON'T */
.katex {
  animation: blurIn 300ms ease-in;
}

@keyframes blurIn {
  from { filter: blur(10px); }  /* Math becomes illegible */
  to { filter: blur(0); }
}
```

### Best Practice Animation Pattern

**Animate the container, not the KaTeX element:**

```jsx
// ✅ CORRECT
<div className="animate-fadeIn">
  <ReactMarkdown
    remarkPlugins={[remarkMath]}
    rehypePlugins={[rehypeKatex]}
  >
    {text}
  </ReactMarkdown>
</div>

// ❌ WRONG
<ReactMarkdown
  className="animate-scale"  // Don't animate ReactMarkdown directly
  remarkPlugins={[remarkMath]}
  rehypePlugins={[rehypeKatex]}
>
  {text}
</ReactMarkdown>
```

**For expand/collapse animation (like ExpandableText):**

```javascript
// Use overlay technique instead of clipping content
const outerStyle = {
  maxHeight: `${currentHeight}px`,
  overflow: "hidden",
};

// Animate height with RAF for integer pixel steps
function step(timestamp) {
  const next = Math.round(startHeight + delta * eased);
  setCurrentHeight(next);  // Integer pixels only
}
```

---

## What Can and Cannot Be Modified

### Component Structure

#### ✅ CAN Modify

**Container Layout:**
```jsx
<div className="grid grid-cols-2 gap-4">
  <ReactMarkdown remarkPlugins={[remarkMath]} rehypePlugins={[rehypeKatex]}>
    {mathText}
  </ReactMarkdown>
</div>
```

**Wrapper Styling:**
```jsx
<article className="prose prose-lg max-w-4xl">
  <ReactMarkdown remarkPlugins={[remarkMath]} rehypePlugins={[rehypeKatex]}>
    {mathText}
  </ReactMarkdown>
</article>
```

**Expand/Collapse Logic:**
```jsx
// You can control visibility, height, etc.
<div style={{ maxHeight: expanded ? 'none' : '200px' }}>
  <ReactMarkdown remarkPlugins={[remarkMath]} rehypePlugins={[rehypeKatex]}>
    {mathText}
  </ReactMarkdown>
</div>
```

#### ❌ CANNOT Modify

**KaTeX Internal HTML:**
```jsx
// DON'T try to modify KaTeX's generated HTML
// This breaks rendering
```

**Font Definitions:**
```css
/* DON'T override KaTeX font stack */
.katex * {
  font-family: 'Arial';  /* Math symbols won't render */
}
```

**Internal Positioning:**
```css
/* DON'T override KaTeX positioning */
.katex .vlist {
  position: relative;  /* KaTeX handles this */
}
```

### Styling Scope

#### ✅ CAN Modify (Container Level)

```css
/* Outer container */
.math-content {
  max-width: 800px;
  padding: 2rem;
  background: white;
  border-radius: 1rem;
}

/* KaTeX wrapper */
.katex {
  background-color: rgba(0, 0, 0, 0.02);
  padding: 0.25rem;
  border-radius: 0.25rem;
}
```

#### ❌ CANNOT Modify (Internal Elements)

```css
/* DON'T style KaTeX internals */
.katex .mord { /* ... */ }
.katex .mbin { /* ... */ }
.katex .vlist { /* ... */ }
```

### Color and Theme

#### ✅ CAN Modify

**Text Color (Inherited):**
```css
.dark-theme .katex {
  color: white;  /* KaTeX inherits this */
}
```

**Background:**
```css
.katex {
  background: linear-gradient(to right, #f0f0f0, #e0e0e0);
}
```

#### ❌ CANNOT Modify Without Breaking

**Individual Symbol Colors:**
```css
/* DON'T */
.katex .mord {
  color: red;  /* Breaks math semantics */
}
```

**Gradient Text:**
```css
/* DON'T */
.katex {
  background: linear-gradient(to right, red, blue);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;  /* Makes math invisible */
}
```

### Math Content

#### ✅ CAN Modify (Via LaTeX)

**Size:**
```latex
$\small x^2$
$\normalsize x^2$
$\large x^2$
$\Large x^2$
```

**Color (Via LaTeX command):**
```latex
$\textcolor{red}{x^2}$
$\textcolor{blue}{y = mx + b}$
```

**Styling:**
```latex
$\mathbf{x}$         // Bold
$\mathit{x}$         // Italic
$\mathsf{x}$         // Sans-serif
$\mathrm{x}$         // Roman
```

#### ❌ CANNOT Modify (CSS Override Won't Work)

```css
/* These won't affect math rendering */
.katex {
  font-size: 2em;      /* Use LaTeX \large instead */
  font-weight: bold;   /* Use \mathbf instead */
  font-style: italic;  /* Use \mathit instead */
}
```

---

## Performance Optimization

### 1. Lazy Load KaTeX

```javascript
// Load KaTeX CSS only when needed
const [showMath, setShowMath] = useState(false);

useEffect(() => {
  if (showMath) {
    import('katex/dist/katex.min.css');
  }
}, [showMath]);
```

### 2. Memoize ReactMarkdown

```javascript
const MemoizedMarkdown = React.memo(
  ({ text }) => (
    <ReactMarkdown
      children={text}
      remarkPlugins={[remarkMath]}
      rehypePlugins={[rehypeKatex]}
    />
  ),
  (prev, next) => prev.text === next.text
);
```

### 3. Debounce Live Preview

```javascript
const [debouncedText, setDebouncedText] = useState(text);

useEffect(() => {
  const timer = setTimeout(() => {
    setDebouncedText(text);
  }, 300);
  return () => clearTimeout(timer);
}, [text]);

// Render with debouncedText
```

### 4. Use Server-Side Rendering

```javascript
// Next.js example
import { renderToString } from 'katex';

export async function getServerSideProps() {
  const html = renderToString('c = \\pm\\sqrt{a^2 + b^2}', {
    throwOnError: false
  });

  return { props: { html } };
}
```

### 5. Optimize Bundle Size

```javascript
// Import only what you need
import renderMathInElement from 'katex/dist/contrib/auto-render';

// Instead of full KaTeX bundle
```

### 6. Cache Rendered Math

```javascript
const mathCache = new Map();

function getCachedMath(latex) {
  if (mathCache.has(latex)) {
    return mathCache.get(latex);
  }
  const html = renderToString(latex);
  mathCache.set(latex, html);
  return html;
}
```

### Performance Metrics

**Typical Rendering Times:**
- Simple inline math (`$x^2$`): ~5ms
- Complex inline math (`$\frac{a}{b} + \sum_{i=0}^n x_i$`): ~15ms
- Display math with matrices: ~30ms
- Full page with 50+ equations: ~500ms

**Optimization Goals:**
- Keep re-renders under 100ms
- Use requestIdleCallback for non-critical math
- Lazy load equations below the fold

---

## Troubleshooting Guide

### Issue: Math Not Rendering

**Symptoms:** Raw LaTeX visible (`$x^2$` shows as text)

**Solutions:**
```javascript
// 1. Verify plugins are loaded
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";

// 2. Check plugin order
<ReactMarkdown
  remarkPlugins={[remarkMath]}      // MUST be first
  rehypePlugins={[rehypeKatex]}     // MUST be second
>

// 3. Verify CSS is imported
import "katex/dist/katex.min.css";
```

### Issue: Blurry Math

**Symptoms:** Math appears fuzzy, especially when wrapping

**Solutions:**
```css
/* Remove GPU acceleration */
.math-container {
  /* Remove these: */
  /* transform: translateZ(0); */
  /* backface-visibility: hidden; */
  /* will-change: transform; */

  /* Add these: */
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: subpixel-antialiased;
}
```

### Issue: Invisible Math

**Symptoms:** White space where math should be

**Solutions:**
```css
/* Override text-fill-color */
.katex,
.katex * {
  -webkit-text-fill-color: currentColor !important;
  background: none !important;
}
```

### Issue: Math Overflows Container

**Symptoms:** Long equations extend beyond parent

**Solutions:**
```css
.katex-display {
  overflow-x: auto;
  overflow-y: hidden;
  max-width: 100%;
}
```

### Issue: Slow Rendering

**Symptoms:** Page lags when displaying many equations

**Solutions:**
```javascript
// 1. Memoize components
const MemoizedMath = React.memo(MathComponent);

// 2. Virtualize long lists
import { FixedSizeList } from 'react-window';

// 3. Lazy load below fold
const observer = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      renderMath(entry.target);
    }
  });
});
```

### Issue: Math Not Updating

**Symptoms:** Changing text doesn't re-render math

**Solutions:**
```javascript
// Use key prop to force re-render
<ReactMarkdown
  key={text}  // Forces new instance when text changes
  children={text}
  remarkPlugins={[remarkMath]}
  rehypePlugins={[rehypeKatex]}
/>
```

### Issue: CSS Conflicts

**Symptoms:** Math styling broken by other CSS

**Solutions:**
```css
/* Import order matters */
@import 'katex/dist/katex.min.css';  /* FIRST */
@import 'your-styles.css';           /* AFTER */

/* Use !important for overrides */
.katex * {
  color: inherit !important;
}
```

---

## Quick Reference

### Essential Imports

```javascript
import ReactMarkdown from "react-markdown";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import "katex/dist/katex.min.css";
```

### Basic Usage

```jsx
<ReactMarkdown
  remarkPlugins={[remarkMath]}
  rehypePlugins={[rehypeKatex]}
>
  {`Inline math: $x^2$ and display math: $$E = mc^2$$`}
</ReactMarkdown>
```

### Safe Styling Template

```css
.katex {
  /* ✅ Safe properties */
  background-color: rgba(0, 0, 0, 0.02);
  padding: 0.25rem;
  border-radius: 0.25rem;
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: subpixel-antialiased;
}

.katex * {
  /* ✅ Prevent conflicts */
  -webkit-text-fill-color: currentColor !important;
  background: none !important;
  text-shadow: none !important;
}
```

### Common LaTeX Commands

```latex
$x^2$                          // Superscript
$x_i$                          // Subscript
$\frac{a}{b}$                  // Fraction
$\sqrt{x}$                     // Square root
$\sum_{i=0}^n$                 // Summation
$\int_0^\infty$                // Integral
$\textcolor{red}{x}$           // Colored text
$\mathbf{x}$                   // Bold
```

---

## Summary

### Key Takeaways

1. **KaTeX requires sub-pixel precision** - Don't force GPU rasterization
2. **Import order matters** - KaTeX CSS must be first
3. **Avoid transforms on math containers** - Breaks sub-pixel positioning
4. **Override prose styles explicitly** - Use `!important` for math overrides
5. **Animate containers, not content** - Keep math static during animations
6. **Test at different zoom levels** - Ensure crisp rendering everywhere
7. **Memoize for performance** - Prevent unnecessary re-renders
8. **Use CSS specificity correctly** - Ensure overrides actually apply

### The Golden Rules

1. ✅ **DO**: Keep math rendering on CPU (sub-pixel antialiasing)
2. ✅ **DO**: Use minimal container styling
3. ✅ **DO**: Test with complex multi-line equations
4. ❌ **DON'T**: Apply transforms to math containers
5. ❌ **DON'T**: Use backdrop filters or blur effects
6. ❌ **DON'T**: Override KaTeX font or positioning styles
7. ❌ **DON'T**: Apply opacity tricks during animation

### Quick Debugging Checklist

- [ ] KaTeX CSS imported first?
- [ ] No GPU-accelerated properties on container?
- [ ] No `backdrop-filter` or `filter: blur()`?
- [ ] Text color override in place?
- [ ] Sub-pixel antialiasing enabled?
- [ ] Tested at 50%, 100%, 150% zoom?
- [ ] Tested with multi-line equations?
- [ ] ReactMarkdown memoized if needed?

---

## Additional Resources

- **KaTeX Documentation**: https://katex.org/docs/
- **Supported Functions**: https://katex.org/docs/supported.html
- **LaTeX Math Reference**: https://en.wikibooks.org/wiki/LaTeX/Mathematics
- **remark-math Plugin**: https://github.com/remarkjs/remark-math
- **rehype-katex Plugin**: https://github.com/remarkjs/remark-math/tree/main/packages/rehype-katex

---

**Document Version**: 1.0
**Last Updated**: 2025-11-18
**Project**: Medjeex Test UI
**Author**: Generated from KaTeX rendering fixes
