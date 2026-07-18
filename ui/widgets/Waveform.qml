// ZYRON/widgets/Waveform.qml
import QtQuick 2.15

Canvas {
    id: canvas
    property bool active: false
    property real amplitude: 0.0
    property real phase: 0.0

    onPaint: {
        var ctx = getContext("2d");
        ctx.clearRect(0, 0, width, height);

        if (!active) {
            // Draw a flat baseline
            ctx.beginPath();
            ctx.moveTo(0, height / 2);
            ctx.lineTo(width, height / 2);
            ctx.strokeStyle = "#1f2438";
            ctx.lineWidth = 2;
            ctx.stroke();
            return;
        }

        // Draw sine wave paths mapping input amplitude
        ctx.lineWidth = 2;
        
        // Draw 3 layers of waves for rich visual effect
        drawSineWave(ctx, 1.0, "#00f0ff", 0.0);
        drawSineWave(ctx, 0.6, "#ab00ff", 0.5);
        drawSineWave(ctx, 0.3, "#00ff88", 1.0);
    }

    function drawSineWave(ctx, scale, color, offset) {
        ctx.beginPath();
        ctx.strokeStyle = color;
        
        for (var x = 0; x < width; x += 5) {
            var y = (height / 2) + Math.sin((x * 0.02) + phase + offset) * (amplitude * 50 * scale);
            if (x === 0) {
                ctx.moveTo(x, y);
            } else {
                ctx.lineTo(x, y);
            }
        }
        ctx.stroke();
    }

    Timer {
        interval: 16 // ~60fps redraw cycle
        running: canvas.active
        repeat: true
        onTriggered: {
            canvas.phase += 0.15;
            canvas.requestPaint();
        }
    }

    onActiveChanged: {
        if (!active) {
            canvas.requestPaint();
        }
    }
}
