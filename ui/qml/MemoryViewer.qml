// ZYRON/ui/qml/MemoryViewer.qml
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../widgets"

Page {
    id: memoryPage
    background: Rectangle { color: "transparent" }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 40
        spacing: 20

        ColumnLayout {
            Text {
                text: "MEMORY LAYER VIEWER"
                font.family: "Orbitron"
                font.pixelSize: 26
                color: "#ffffff"
            }
            Text {
                text: "SEARCH AND MODIFY SEMANTIC VECTORS AND RELATIONAL LOGS"
                font.family: "Inter"
                font.pixelSize: 10
                color: "#8A94B7"
            }
        }

        // Search inputs
        RowLayout {
            Layout.fillWidth: true
            spacing: 15

            TextField {
                id: searchBar
                placeholderText: "Search semantic memories..."
                font.family: "Inter"
                font.pixelSize: 13
                Layout.fillWidth: true
                color: "#ffffff"
                background: Rectangle {
                    color: "#0a0b16"
                    border.color: "#1f2438"
                    border.width: 1
                    radius: 8
                }
            }
            GlowButton {
                text: "QUERY"
                Layout.preferredWidth: 100
                glowColor: "#00E5FF"
            }
        }

        RowLayout {
            spacing: 20
            Layout.fillWidth: true
            Layout.fillHeight: true

            // SQL RELATIONAL LIST
            GlassPanel {
                Layout.fillWidth: true
                Layout.fillHeight: parent
                glowColor: "#00ff88"

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 15
                    Text {
                        text: "RELATIONAL LOGS (SQLite)"
                        font.family: "Orbitron"
                        color: "#00ff88"
                        font.pixelSize: 13
                    }
                    
                    ListView {
                        id: sqliteList
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        model: ListModel {
                            id: sqlModel
                            ListElement { entryId: "s1"; content: "Setting: ollama_url -> http://localhost:11434" }
                            ListElement { entryId: "s2"; content: "Setting: system_volume -> 80" }
                            ListElement { entryId: "s3"; content: "Message: User asked to list files" }
                        }
                        delegate: RowLayout {
                            width: sqliteList.width
                            spacing: 10
                            Text {
                                text: "• " + model.content
                                font.family: "Inter"
                                color: "#ffffff"
                                font.pixelSize: 12
                                Layout.fillWidth: true
                                wrapMode: Text.WordWrap
                            }
                            GlowButton {
                                text: "DEL"
                                glowColor: "#ff0055"
                                Layout.preferredWidth: 50
                                onClicked: sqlModel.remove(index)
                            }
                        }
                    }
                }
            }

            // ChromaDB VECTOR LIST
            GlassPanel {
                Layout.fillWidth: true
                Layout.fillHeight: parent
                glowColor: "#00E5FF"

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 15
                    Text {
                        text: "SEMANTIC VECTORS (ChromaDB)"
                        font.family: "Orbitron"
                        color: "#00E5FF"
                        font.pixelSize: 13
                    }

                    ListView {
                        id: chromaList
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        model: ListModel {
                            id: chromaModel
                            ListElement { entryId: "c1"; content: "User likes coding in Python" }
                            ListElement { entryId: "c2"; content: "User system has GTX 4060 graphics card" }
                            ListElement { entryId: "c3"; content: "Recent workspace is Pictures/ZYRON" }
                        }
                        delegate: RowLayout {
                            width: chromaList.width
                            spacing: 10
                            Text {
                                text: ":: " + model.content
                                font.family: "Inter"
                                color: "#ffffff"
                                font.pixelSize: 12
                                Layout.fillWidth: true
                                wrapMode: Text.WordWrap
                            }
                            GlowButton {
                                text: "DEL"
                                glowColor: "#ff0055"
                                Layout.preferredWidth: 50
                                onClicked: chromaModel.remove(index)
                            }
                        }
                    }
                }
            }
        }
    }
}
