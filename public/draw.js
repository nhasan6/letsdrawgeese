let strokes = []; 
let current = null; // stroke being drawn right now

// Get elements based on the current state of the screen
const canvas = document.getElementById("drawing-pad");
const ctx = canvas.getContext("2d");
const statusElement = document.getElementById("status");
const submitButton = document.getElementById("submit-btn");

// ==========================================
// Drawing Functions
// ==========================================

function drawSegment([x1, y1], [x2, y2]) {
    /* Draws a stroke starting at (x1, y1) and ending at (x2, y2) */
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke(); // renders using current stroke style (set in setupCanvas)
}

function drawDot([x, y]) {
    /* Draws a filled dot at (x, y) with diametre equal to the current line width (ctx.lineWidth) */
    ctx.beginPath();
    ctx.arc(x, y, ctx.lineWidth / 2, 0, Math.PI *2);
    ctx.fill();
}

function redraw() {
    /* Draws all the strokes in strokes to the canvas */
    ctx.clearRect(0, 0, canvas.clientWidth, canvas.clientHeight);
    for (const stroke of strokes) {
        drawDot(stroke[0]);
        for (let i = 1; i < stroke.length; i++) {
            drawSegment(stroke[i-1], stroke[i]);
        }
    }

}

function setupCanvas() {
    /* Configurations for the HTML canvas object */
    const dpr = window.devicePixelRatio || 1; // device pixel ratio
    canvas.width = Math.round(canvas.clientWidth * dpr);
    canvas.height = Math.round(canvas.clientHeight * dpr);

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.lineWidth = 3;
    ctx.lineCap = "round"; // rounds the edges of open lines
    ctx.lineJoin = "round"; // rounds the corners where 2 connected line segments meet
    ctx.strokeStyle = "#222";
    ctx.fillStyle = "#222";

    redraw(); // resizing clears the canvas
}

// ==========================================
// Pointer Events
// ==========================================

function getPosition(e) {
    /* Returns the (x, y) position of the mouse, shifted so that the origin is the top-left of the canvas rather than the top-left of the browser*/
    const r = canvas.getBoundingClientRect();
    return [
        Math.round(e.clientX - r.left - canvas.clientLeft),
        Math.round(e.clientY - r.top - canvas.clientTop),
    ]
}

canvas.addEventListener("pointerdown", (e) => {
    if (!e.isPrimary || e.button !== 0) return; // ignore 2nd fingers or right clicks
    canvas.setPointerCapture(e.pointerId); // 
    const p = getPosition(e);
    current = [p];
    strokes.push(current);
    drawDot(p);
})

canvas.addEventListener("pointermove", (e) => {
    if (!current || !e.isPrimary) return; // not drawing rn
    const p = getPosition(e);
    const last = current[current.length - 1];
    if (p[0] === last[0] && p[1] === last[1]) return; // skip duplicate points
    current.push(p);
    drawSegment(last, p); // draw the new stroke
})

function endStroke(e) {
    if (e.isPrimary) {
        current = null;
    }
}
canvas.addEventListener("pointerup", endStroke);
canvas.addEventListener("pointercancel", endStroke); // i.e. touch is interrupted
// ==========================================
// Button Functions
// ==========================================

function undo(){
    current = null;
    strokes.pop();
    redraw();
}

function clear() {
    current = null;
    strokes = [];
    redraw();
}

async function submit() {
    if (strokes.length === 0) {
        statusElement.textContent = "Draw a goose first!";
        return;
    } 
    const payload = {
        strokes,
        width: canvas.clientWidth,
        height: canvas.clientHeight,
    };
    submitButton.disabled = true;               // prevent double submits
    statusElement.textContent = "Saving…";
    try {
        const res = await fetch("/api/submit", {
            method: "POST",
            headers: { "Content-Type": "application/json"},
            body: JSON.stringify(payload),
        });
        const data = await res.json().catch(() => ({})); // in case the response body isn't JSON
        if (res.ok && data.ok) {
            clear();
            statusElement.textContent = "Thanks! Your goose has been saved 🪿";
        } else {
            statusElement.textContent = data.error || "Couldn't save, please try again.";
        } 
    } catch {
        statusElement.textContent = "Network error, please try again."; // offline, server down
    } finally {
        submitButton.disabled = false; // re-enable button after attempt
    }
}


// Buttons
document.getElementById("undo-btn").addEventListener("click", undo);
document.getElementById("clear-btn").addEventListener("click", clear);
submitButton.addEventListener("click", submit);

setupCanvas();
window.addEventListener("resize", setupCanvas); // rotating mobile device changes canvas dimensions