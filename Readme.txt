
This project introduces a Human-Centric CSS Engine — a custom CSS
DSL (Domain-Specific Language) that allows CSS to directly read
DOM properties, layout metrics, and runtime values without writing
JavaScript.

The goal is to remove layout guesswork, hacks, and magic numbers
by letting CSS understand the UI at runtime.

--------------------------------------------------------------------
 CORE IDEA
--------------------------------------------------------------------

Traditional CSS is static.
Modern UI layouts are dynamic.

This engine allows CSS to:
- Read element dimensions
- Read computed styles
- Read layout positions
- Read scroll and offset data
- React to viewport-specific DOM trees

All values are resolved at runtime and can be used directly
inside CSS properties and calc().


====================================================================
 1. CONNECTING EXTERNAL CSS
====================================================================

There are multiple ways to connect external CSS depending on
your use case and environment.

--------------------------------------------------------------------
 1.1 CDN-BASED CSS (RECOMMENDED)
--------------------------------------------------------------------

If your CSS file is hosted on a CDN, pass it through the script tag
using the `data-css` attribute:

    <script src="engine.js" data-css="[cdnLink]"></script>

Multiple CDN files can be passed like this:

    data-css="[link1][link2][link3]"

If your external CSS is from the same origin and fully CORS-compliant,
you do NOT need `data-css`.

You can simply use:

    <link rel="stylesheet" href="style.css">


--------------------------------------------------------------------
 1.2 LOCAL CSS (VS CODE EXTENSION)
--------------------------------------------------------------------

If your CSS file is local and not CORS-compliant, use the provided
VS Code extension to sync the file into HTML.

STEPS:

1) Open the Extensions tab in VS Code
2) Open the dropdown menu
3) Select "Install from VSIX"
4) Choose the file:
       file-sync-0.0.1.vsix
5) Open User Settings (JSON):
       Ctrl + ,
       or
       Ctrl + Shift + P → Preferences: Open User Settings (JSON)

6) Configure the extension:

    {
        "from": "Css/style.css",
        "to": "index.html"
    }

Notes:
- Do NOT include "./" in the path
- Paths are relative by default
- The target HTML file MUST contain an empty <style> tag

7) Reload the VS Code window:
       Ctrl + Shift + P → Developer: Reload Window

Now, whenever you save the CSS file, its content is copied
into the HTML <style> tag automatically.


--------------------------------------------------------------------
 1.3 LOCAL CSS (PYTHON SCRIPT)
--------------------------------------------------------------------

If you are not using VS Code, use the provided Python script.

FILE:
    script.py

REQUIREMENTS:
- Python installed
- Libraries:
    - pynput
    - watchdog

USAGE:
1) Run script.py
2) Press Left Shift + Right Shift
3) Select the CSS file
4) Select the HTML file
5) Click "Start Watcher"

The script watches the CSS file and injects changes into
the HTML <style> tag.

IMPORTANT:
- The HTML file MUST contain an empty <style> tag
- Press Left Shift + Right Shift again to stop the watcher


--------------------------------------------------------------------
 1.4 LAST OPTION
--------------------------------------------------------------------

If none of the above solutions work, write your CSS directly
inside the HTML <style> tag.


====================================================================
 2. CORE SYNTAX RULES
====================================================================

IMPORTANT RULES:

1) All DSL variables ALWAYS start with THREE dashes:
       ---

2) --H is NOT the same as --height

   --H        → clientHeight
   --height   → computed CSS height property

3) All resolved values are in PIXELS


====================================================================
 3. BASIC ELEMENT READING
====================================================================

Read clientHeight of all elements with a class:

    var(---element-class--H)

Read computed CSS properties:

    var(---element-class--font-size)
    var(---element-class--background)
    var(---element-class--min-height)

These values can be used inside calc():

    width: calc(var(---box--width) * 2);


====================================================================
 4. NESTED SELECTION SYNTAX
====================================================================

--------------------------------------------------------------------
 4.1 NESTED CLASS
--------------------------------------------------------------------

    var(---parent___child--width)

- Reads the FIRST `.child` inside `.parent`
- Uses THREE underscores between selectors


--------------------------------------------------------------------
 4.2 NESTED TAG
--------------------------------------------------------------------

    var(---parent____h2--min-width)

- Reads the FIRST <h2> inside `.parent`
- Uses FOUR underscores


--------------------------------------------------------------------
 4.3 NESTED ID
--------------------------------------------------------------------

    var(---parent_____myDiv)

- Reads the element with id `myDiv`
- Uses FIVE underscores


====================================================================
 5. DOCUMENT-LEVEL SELECTION
====================================================================

Read an element anywhere in the document:

    ---___tagName--H

Read an element by ID anywhere in the document:

    ---____IdName


====================================================================
 6. JAVASCRIPT POWERS INSIDE CSS
====================================================================

This engine exposes DOM APIs directly through CSS syntax.

--------------------------------------------------------------------
 6.1 getBoundingClientRect
--------------------------------------------------------------------

    --CRH → height
    --CRW → width
    --CRT → top
    --CRB → bottom
    --CRX → x
    --CRY → y
    --CRL → left
    --CRR → right

Example:

    var(---box--CRH)


--------------------------------------------------------------------
 6.2 CLIENT METRICS
--------------------------------------------------------------------

    --CH → clientHeight
    --CW → clientWidth
    --CT → clientTop
    --CL → clientLeft


--------------------------------------------------------------------
 6.3 SCROLL METRICS
--------------------------------------------------------------------

    --SH → scrollHeight
    --SW → scrollWidth
    --ST → scrollTop
    --SL → scrollLeft


--------------------------------------------------------------------
 6.4 OFFSET METRICS
--------------------------------------------------------------------

    --OH → offsetHeight
    --OW → offsetWidth
    --OT → offsetTop
    --OL → offsetLeft


--------------------------------------------------------------------
 VISUAL SIZE RULE
--------------------------------------------------------------------

clientHeight and clientWidth DO NOT include transforms.

If you need the visual size of the UI after scale or zoom,
use:

    --CRH
    --CRW


====================================================================
 7. SEPARATION ARCHITECTURE
====================================================================

Separation Architecture allows serving ENTIRELY DIFFERENT UIs
for different devices — not just CSS adjustments.

Instead of bending one layout into another, you define
multiple DOM structures and activate them per viewport.

You can pass "data-sepration" as attribute on the
script tag to set sepration Architecture true
<script src="./engine.js" data-sepration="true"></script>

--------------------------------------------------------------------
 7.1 LAYOUT DECLARATION
--------------------------------------------------------------------

    <section class="@page-layout" data-layout="desktop"></section>
    <section class="@page-layout" data-layout="phone"></section>


--------------------------------------------------------------------
 7.2 MEDIA CONTROL
--------------------------------------------------------------------

    @media (min-width: 480px) {
        .desktop-layout {
            display: contents;
        }
        .phone-layout {
            display: none;
        }
    }

    @media (max-width: 480px) {
        .desktop-layout {
            display: none;
        }
        .phone-layout {
            display: contents;
        }
    }


--------------------------------------------------------------------
 7.3 RESOLUTION RULE
--------------------------------------------------------------------

1) If Separation Architecture is used and multiple elements share
   the same selector, the engine resolves ONLY the element inside
   the active viewport layout.

2) If Separation Architecture is NOT used, the engine behaves as a
   normal DOM reader.


====================================================================
 8. UNSUPPORTED FEATURES & WORKAROUNDS
====================================================================

--------------------------------------------------------------------
 8.1 PSEUDO-ELEMENTS
--------------------------------------------------------------------

Pseudo-elements are not part of the DOM and cannot be read directly.

WORKAROUND:
Use local CSS variables on the parent element.

Example:

    .wrapper {
        --wrapper-after-width: calc(100dvh + 100dvw);
    }

    .wrapper::after {
        content: "";
        width: var(--wrapper-after-width);
    }

    .box {
        width: var(---wrapper----wrapper-after-width);
    }


--------------------------------------------------------------------
 8.2 INLINE ELEMENTS
--------------------------------------------------------------------

Reading height or width of inline elements returns 0.

WORKAROUND:
Change display to inline-block or block.


--------------------------------------------------------------------
 8.3 TRANSFORM & ZOOM
--------------------------------------------------------------------

clientHeight and clientWidth ignore transforms and zoom.

WORKAROUND:
- Read original size
- Multiply by transform scale manually


====================================================================
 FINAL NOTES
====================================================================

This engine is intentionally opinionated.

It prioritizes:
- Human logic over browser guesswork
- Explicit layout control over hacks
- Deterministic UI over responsive workarounds

This is a system for developers who want CONTROL.
