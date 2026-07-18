// ZYRON/ui/qml/Splash.qml
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../widgets"
import "../animations"

Item {
    id: splashScreen
    anchors.fill: parent
    signal bootComplete()

    property real progress: 0.0
    property string currentTask: "Initializing environment verifier..."

    // Animated particle field in splash background
    ParticleField {
        anchors.fill: parent
        performanceMode: false
    }

    ColumnLayout {
        anchors.centerIn: parent
        spacing: 30

        // 1. ZYRON Logo Materialization Container
        Item {
            Layout.preferredWidth: 200
            Layout.preferredHeight: 200
            Layout.alignment: Qt.AlignHCenter

            Rectangle {
                id: logoRing
                anchors.fill: parent
                radius: 100
                color: "transparent"
                border.color: "#00E5FF"
                border.width: 3
                scale: 0.8
                opacity: 0.0

                // Radial pulse animation
                SequentialAnimation on border.width {
                    loops: Animation.Infinite
                    NumberAnimation { from: 3; to: 8; duration: 1000; easing.type: Easing.InOutSine }
                    NumberAnimation { from: 8; to: 3; duration: 1000; easing.type: Easing.InOutSine }
                }

                Text {
                    anchors.centerIn: parent
                    text: "Z"
                    font.family: "Orbitron"
                    font.pixelSize: 72
                    color: "#ffffff"
                    font.bold: true
                }
            }

            // Materialization scale and opacity trigger
            ParallelAnimation {
                running: true
                NumberAnimation { target: logoRing; property: "opacity"; from: 0.0; to: 1.0; duration: 1200; easing.type: Easing.OutQuad }
                NumberAnimation { target: logoRing; property: "scale"; from: 0.5; to: 1.0; duration: 1200; easing.type: Easing.OutBack }
            }
        }

        // 2. Loading text & task progress
        ColumnLayout {
            Layout.alignment: Qt.AlignHCenter
            spacing: 8

            Text {
                text: "BOOTING ZYRON CORE"
                font.family: "Orbitron"
                font.pixelSize: 14
                font.bold: true
                color: "#00E5FF"
                Layout.alignment: Qt.AlignHCenter
            }

            Text {
                text: splashScreen.currentTask
                font.family: "Inter"
                font.pixelSize: 11
                color: "#8A94B7"
                Layout.alignment: Qt.AlignHCenter
            }
        }

        // 3. Progress Bar Component
        Rectangle {
            Layout.preferredWidth: 320
            Layout.preferredHeight: 6
            color: "#161b2b"
            radius: 3
            Layout.alignment: Qt.AlignHCenter

            Rectangle {
                id: progressBarIndicator
                height: parent.height
                width: parent.width * splashScreen.progress
                color: "#00E5FF"
                radius: 3

                Behavior on width {
                    NumberAnimation { duration: 250; easing.type: Easing.OutQuad }
                }
            }
        }
    }

    // Loader Simulator: feeds progress signals
    Timer {
        id: simulationTimer
        interval: 600
        running: true
        repeat: true
        property int step: 0
        onTriggered: {
            step++;
            if (step === 1) {
                splashScreen.progress = 0.2;
                splashScreen.currentTask = "Checking local Python installation...";
            } else if (step === 2) {
                splashScreen.progress = 0.4;
                splashScreen.currentTask = "Pinging local Ollama backend...";
            } else if (step === 3) {
                splashScreen.progress = 0.6;
                splashScreen.currentTask = "Verifying database migrations...";
            } else if (step === 4) {
                splashScreen.progress = 0.8;
                splashScreen.currentTask = "Loading local voice pipelines...";
            } else if (step === 5) {
                splashScreen.progress = 1.0;
                splashScreen.currentTask = "Initialization complete. Activating interface...";
            } else if (step === 6) {
                simulationTimer.stop();
                splashScreen.bootComplete();
            }
        }
    }
}
