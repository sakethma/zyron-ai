// ZYRON/ui/qml/SystemMonitor.qml
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../widgets"

Page {
    id: sysMonitorPage
    background: Rectangle { color: "transparent" }

    // History data arrays
    property var cpuHistory: []
    property var ramHistory: []
    property int maxDataPoints: 50

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 40
        spacing: 20

        ColumnLayout {
            Text {
                text: "SYSTEM HARDWARE TELEMETRY"
                font.family: "Orbitron"
                font.pixelSize: 26
                color: "#ffffff"
            }
            Text {
                text: "DETAILED RESOURCE ACTIVITY GRAPHS"
                font.family: "Inter"
                font.pixelSize: 10
                color: "#8A94B7"
            }
        }

        // Live graphs
        RowLayout {
            spacing: 25
            Layout.fillWidth: true
            Layout.fillHeight: true

            // CPU Chart
            GlassPanel {
                Layout.fillWidth: true
                Layout.fillHeight: parent
                glowColor: "#00E5FF"

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 10
                    Text { text: "CPU UTILIZATION HISTORY"; font.family: "Orbitron"; color: "#00E5FF"; font.pixelSize: 12 }
                    
                    Canvas {
                        id: cpuCanvas
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        onPaint: {
                            var ctx = getContext("2d");
                            ctx.clearRect(0, 0, width, height);

                            // Draw grid lines
                            ctx.strokeStyle = "#161b2b";
                            ctx.lineWidth = 1;
                            for (var i = 0; i < height; i += 30) {
                                ctx.beginPath();
                                ctx.moveTo(0, i);
                                ctx.lineTo(width, i);
                                ctx.stroke();
                            }

                            // Draw data lines
                            if (cpuHistory.length < 2) return;
                            ctx.beginPath();
                            ctx.strokeStyle = "#00E5FF";
                            ctx.lineWidth = 2;
                            var stepX = width / maxDataPoints;
                            for (var j = 0; j < cpuHistory.length; j++) {
                                var x = j * stepX;
                                var y = height - (cpuHistory[j] / 100 * height);
                                if (j === 0) ctx.moveTo(x, y);
                                else ctx.lineTo(x, y);
                            }
                            ctx.stroke();
                        }
                    }
                }
            }

            // RAM Chart
            GlassPanel {
                Layout.fillWidth: true
                Layout.fillHeight: parent
                glowColor: "#ab00ff"

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 10
                    Text { text: "RAM UTILIZATION HISTORY"; font.family: "Orbitron"; color: "#ab00ff"; font.pixelSize: 12 }

                    Canvas {
                        id: ramCanvas
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        onPaint: {
                            var ctx = getContext("2d");
                            ctx.clearRect(0, 0, width, height);

                            // Draw grid lines
                            ctx.strokeStyle = "#161b2b";
                            ctx.lineWidth = 1;
                            for (var i = 0; i < height; i += 30) {
                                ctx.beginPath();
                                ctx.moveTo(0, i);
                                ctx.lineTo(width, i);
                                ctx.stroke();
                            }

                            // Draw data lines
                            if (ramHistory.length < 2) return;
                            ctx.beginPath();
                            ctx.strokeStyle = "#ab00ff";
                            ctx.lineWidth = 2;
                            var stepX = width / maxDataPoints;
                            for (var j = 0; j < ramHistory.length; j++) {
                                var x = j * stepX;
                                var y = height - (ramHistory[j] / 100 * height);
                                if (j === 0) ctx.moveTo(x, y);
                                else ctx.lineTo(x, y);
                            }
                            ctx.stroke();
                        }
                    }
                }
            }
        }
    }

    // Timer to pull metrics from systemController
    Timer {
        interval: 1000
        running: true
        repeat: true
        onTriggered: {
            var cpu = systemController.cpuUsage;
            var ram = systemController.ramUsage;

            cpuHistory.push(cpu);
            ramHistory.push(ram);

            if (cpuHistory.length > maxDataPoints) cpuHistory.shift();
            if (ramHistory.length > maxDataPoints) ramHistory.shift();

            cpuCanvas.requestPaint();
            ramCanvas.requestPaint();
        }
    }
}
