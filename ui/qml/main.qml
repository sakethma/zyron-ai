// ZYRON/ui/qml/main.qml
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../widgets"

ApplicationWindow {
    id: window
    width: 1280
    height: 720
    visible: true
    title: "ZYRON // local desktop assistant"
    color: "#060818" // Theme.background equivalent

    // 1. Particle Background rendering behind panels
    ParticleField {
        id: bgParticles
        anchors.fill: parent
        performanceMode: false // bound to configuration factors in production
    }

    // 2. Stack Layout dividing boot Splash vs active Interface
    StackLayout {
        id: appRootStack
        anchors.fill: parent
        currentIndex: 0 // Starts on Splash bootloader view

        Splash {
            id: splashScreen
            onBootComplete: appRootStack.currentIndex = 1
        }

        // Active layout screen shell
        RowLayout {
            spacing: 0

            // Left Sidebar Glass Panel Navigation
            GlassPanel {
                id: sidebar
                Layout.preferredWidth: 260
                Layout.fillHeight: parent
                glowColor: "#00E5FF" // Design token accent

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 15
                    spacing: 12

                    Text {
                        text: "ZYRON"
                        font.family: "Orbitron"
                        font.pixelSize: 26
                        font.bold: true
                        color: "#ffffff"
                        Layout.alignment: Qt.AlignHCenter
                    }

                    Text {
                        text: "OFFLINE COGNITIVE SUITE"
                        font.family: "Inter"
                        font.pixelSize: 9
                        color: "#00E5FF"
                        font.bold: true
                        Layout.alignment: Qt.AlignHCenter
                    }

                    Rectangle {
                        Layout.fillWidth: true
                        height: 1
                        color: Qt.rgba(255, 255, 255, 0.05)
                    }

                    ScrollView {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true

                        ColumnLayout {
                            width: parent.width
                            spacing: 8

                            GlowButton { text: "Dashboard"; onClicked: mainController.navigateTo("dashboard") }
                            GlowButton { text: "AI Chat Console"; onClicked: mainController.navigateTo("chat") }
                            GlowButton { text: "Voice Command"; onClicked: mainController.navigateTo("voice") }
                            GlowButton { text: "System Monitor"; onClicked: mainController.navigateTo("monitor") }
                            GlowButton { text: "Memory Registry"; onClicked: mainController.navigateTo("memory") }
                            GlowButton { text: "Plugin Manager"; onClicked: mainController.navigateTo("plugins") }
                            GlowButton { text: "Model Downloads"; onClicked: mainController.navigateTo("downloads") }
                            GlowButton { text: "Developer Console"; onClicked: mainController.navigateTo("console") }
                            GlowButton { text: "System Config"; onClicked: mainController.navigateTo("settings") }
                        }
                    }

                    Rectangle {
                        Layout.fillWidth: true
                        height: 1
                        color: Qt.rgba(255, 255, 255, 0.05)
                    }

                    Text {
                        text: "Core Mode: OFFLINE"
                        color: "#8A94B7"
                        font.family: "Orbitron"
                        font.pixelSize: 11
                        Layout.alignment: Qt.AlignHCenter
                    }
                }
            }

            // Central page display swapper
            StackLayout {
                id: mainPagesStack
                Layout.fillWidth: true
                Layout.fillHeight: parent
                currentIndex: {
                    if (mainController.currentView === "dashboard") return 0;
                    if (mainController.currentView === "chat") return 1;
                    if (mainController.currentView === "voice") return 2;
                    if (mainController.currentView === "monitor") return 3;
                    if (mainController.currentView === "memory") return 4;
                    if (mainController.currentView === "plugins") return 5;
                    if (mainController.currentView === "downloads") return 6;
                    if (mainController.currentView === "console") return 7;
                    if (mainController.currentView === "settings") return 8;
                    return 0;
                }

                Dashboard { id: dashboardPage }
                Chat { id: chatPage }
                Voice { id: voicePage }
                SystemMonitor { id: monitorPage }
                MemoryViewer { id: memoryPage }
                PluginManager { id: pluginsPage }
                Downloads { id: downloadsPage }
                DevConsole { id: consolePage }
                Settings { id: settingsPage }
            }
        }
    }

    // 3. Safety Confirmation Gate overlay
    Rectangle {
        id: safetyOverlay
        anchors.fill: parent
        color: "#ee060818" // Deep transparent backdrop shadow
        visible: false

        GlassPanel {
            width: 480
            height: 280
            anchors.centerIn: parent
            glowColor: "#ff0055" // Warning hot pink border glow

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 30
                spacing: 20

                Text {
                    text: "⚠️ SECURITY VERIFICATION GATE"
                    font.family: "Orbitron"
                    font.pixelSize: 18
                    color: "#ff0055"
                    Layout.alignment: Qt.AlignHCenter
                }

                Text {
                    id: safetyMsg
                    text: "Zyron is requesting execution of a HIGH-RISK action."
                    font.family: "Inter"
                    font.pixelSize: 13
                    color: "#ffffff"
                    wrapMode: Text.WordWrap
                    Layout.fillWidth: true
                }

                RowLayout {
                    spacing: 20
                    Layout.alignment: Qt.AlignHCenter

                    GlowButton {
                        text: "Approve Execution"
                        glowColor: "#00ff88"
                        onClicked: {
                            mainController.resolveSafetyGate(true);
                            safetyOverlay.visible = false;
                        }
                    }

                    GlowButton {
                        text: "Cancel Action"
                        glowColor: "#ff0055"
                        onClicked: {
                            mainController.resolveSafetyGate(false);
                            safetyOverlay.visible = false;
                        }
                    }
                }
            }
        }
    }

    Connections {
        target: mainController
        function onRequestSafetyConfirmation(tool_name, arguments_desc) {
            safetyMsg.text = "Zyron requests approval to execute tool:\n\nAction: " + tool_name + "\nArguments: " + arguments_desc;
            safetyOverlay.visible = true;
        }
    }
}
