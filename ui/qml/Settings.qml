// ZYRON/ui/qml/Settings.qml
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../widgets"

Page {
    id: settingsPage
    background: Rectangle { color: "transparent" }

    ScrollView {
        anchors.fill: parent
        anchors.margins: 40
        clip: true

        ColumnLayout {
            width: parent.width - 25
            spacing: 25

            Text {
                text: "SYSTEM SETTINGS"
                font.family: "Orbitron"
                font.pixelSize: 28
                color: "#ffffff"
            }

            // Section 1: AI & Voice Config
            GlassPanel {
                Layout.fillWidth: true
                Layout.preferredHeight: 320
                glowColor: "#00E5FF"

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 20
                    spacing: 15

                    Text {
                        text: "COGNITION & SPEECH CONFIG"
                        font.family: "Orbitron"
                        font.pixelSize: 14
                        color: "#00E5FF"
                    }

                    RowLayout {
                        spacing: 20
                        Text { text: "Active Model:"; font.family: "Inter"; color: "#ffffff"; Layout.preferredWidth: 140 }
                        ComboBox {
                            model: ["gemma3:4b", "qwen2.5:3b", "llama3.2:3b", "phi3:mini"]
                            onActivated: systemController.updateSetting("active_model", currentText)
                        }
                    }

                    RowLayout {
                        spacing: 20
                        Text { text: "Wake Word Sens:"; font.family: "Inter"; color: "#ffffff"; Layout.preferredWidth: 140 }
                        Slider {
                            id: sensSlider
                            from: 0.1; to: 1.0; value: 0.5
                            Layout.fillWidth: true
                            onMoved: systemController.updateSetting("wake_word_sensitivity", value.toFixed(2))
                        }
                        Text { text: sensSlider.value.toFixed(2); color: "#00E5FF"; font.family: "Orbitron" }
                    }

                    RowLayout {
                        spacing: 20
                        Text { text: "Voice Speech Volume:"; font.family: "Inter"; color: "#ffffff"; Layout.preferredWidth: 140 }
                        Slider {
                            id: volSlider
                            from: 0; to: 100; value: 80
                            Layout.fillWidth: true
                            onMoved: systemController.updateSetting("system_volume", Math.round(value).toString())
                        }
                        Text { text: Math.round(volSlider.value) + "%"; color: "#00E5FF"; font.family: "Orbitron" }
                    }

                    RowLayout {
                        spacing: 20
                        Text { text: "Language Choice:"; font.family: "Inter"; color: "#ffffff"; Layout.preferredWidth: 140 }
                        ComboBox {
                            model: ["English (US)", "English (UK)", "Spanish", "German", "French"]
                            onActivated: systemController.updateSetting("speech_language", currentText)
                        }
                    }
                }
            }

            // Section 2: General & Privacy Config
            GlassPanel {
                Layout.fillWidth: true
                Layout.preferredHeight: 300
                glowColor: "#ab00ff"

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 20
                    spacing: 15

                    Text {
                        text: "PERSONALIZATION & PRIVACY"
                        font.family: "Orbitron"
                        font.pixelSize: 14
                        color: "#ab00ff"
                    }

                    RowLayout {
                        spacing: 20
                        Text { text: "Theme Palette:"; font.family: "Inter"; color: "#ffffff"; Layout.preferredWidth: 140 }
                        ComboBox {
                            model: ["Cyberpunk Dark", "Glassmorphic Light", "Matrix Green"]
                            onActivated: systemController.updateSetting("theme_style", currentText)
                        }
                    }

                    RowLayout {
                        spacing: 20
                        Text { text: "Animation Speed:"; font.family: "Inter"; color: "#ffffff"; Layout.preferredWidth: 140 }
                        Slider {
                            id: animSlider
                            from: 0.5; to: 2.0; value: 1.0
                            Layout.fillWidth: true
                            onMoved: systemController.updateSetting("animation_speed_factor", value.toFixed(2))
                        }
                        Text { text: animSlider.value.toFixed(1) + "x"; color: "#ab00ff"; font.family: "Orbitron" }
                    }

                    RowLayout {
                        spacing: 20
                        Text { text: "Run on Windows Startup:"; font.family: "Inter"; color: "#ffffff"; Layout.preferredWidth: 200 }
                        Switch {
                            checked: true
                            onToggled: systemController.updateSetting("run_on_startup", checked.toString())
                        }
                    }

                    RowLayout {
                        spacing: 20
                        Text { text: "Record Conversation History Logs:"; font.family: "Inter"; color: "#ffffff"; Layout.preferredWidth: 200 }
                        Switch {
                            checked: true
                            onToggled: systemController.updateSetting("record_history_logs", checked.toString())
                        }
                    }
                }
            }
        }
    }
}
