// ZYRON/ui/qml/Chat.qml
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../widgets"
import "../animations"

Page {
    id: chatPage
    background: Rectangle { color: "transparent" }

    property bool isUserScrolling: false

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 40
        spacing: 20

        // Chat Header with Model Selection
        RowLayout {
            Layout.fillWidth: true
            ColumnLayout {
                Text {
                    text: "AI COGNITIVE CHAT"
                    font.family: "Orbitron"
                    font.pixelSize: 26
                    color: "#ffffff"
                }
                Text {
                    text: "LOCAL OFFLINE MODEL SELECTION"
                    font.family: "Inter"
                    font.pixelSize: 10
                    color: "#8A94B7"
                }
            }
            Item { Layout.fillWidth: true }

            ComboBox {
                id: modelSelector
                model: chatController.availableModels
                font.family: "Orbitron"
                font.pixelSize: 12
                currentIndex: chatController.availableModels.indexOf(chatController.currentModel)
                onActivated: {
                    chatController.selectModel(currentText)
                }
            }
        }

        // Messages Box
        GlassPanel {
            Layout.fillWidth: true
            Layout.fillHeight: true
            glowColor: "#00E5FF"

            ScrollView {
                id: chatScroll
                anchors.fill: parent
                anchors.margins: 10
                clip: true

                ListView {
                    id: chatLog
                    width: parent.width - 20
                    spacing: 20
                    
                    onContentYChanged: {
                        if (chatLog.contentHeight > chatLog.height) {
                            var isAtBottom = (chatLog.contentY + chatLog.height >= chatLog.contentHeight - 10);
                            chatPage.isUserScrolling = !isAtBottom;
                        }
                    }

                    model: ListModel {
                        id: chatMessagesModel
                        ListElement { role: "assistant"; message: "Cognitive connection established. How can I assist you offline?"; isStreaming: false }
                    }

                    delegate: ColumnLayout {
                        width: chatLog.width
                        spacing: 6

                        // Message Owner Header
                        Text {
                            text: model.role.toUpperCase()
                            font.family: "Orbitron"
                            font.bold: true
                            font.pixelSize: 11
                            color: model.role === "user" ? "#00ff88" : "#00E5FF"
                        }

                        // Message body formatting
                        Rectangle {
                            Layout.fillWidth: true
                            Layout.preferredHeight: contentText.implicitHeight + 20
                            color: model.role === "user" ? Qt.rgba(0, 229, 255, 0.05) : Qt.rgba(255, 255, 255, 0.02)
                            radius: 8
                            border.color: model.role === "user" ? Qt.rgba(0, 229, 255, 0.15) : "transparent"
                            border.width: 1

                            Text {
                                id: contentText
                                text: model.message
                                anchors.fill: parent
                                anchors.margins: 10
                                font.family: model.message.indexOf("```") !== -1 ? "JetBrains Mono" : "Inter"
                                font.pixelSize: 13
                                color: "#ffffff"
                                wrapMode: Text.WordWrap

                                // Simple highlights for code blocks in QML
                                onTextChanged: {
                                    if (text.indexOf("```") !== -1) {
                                        // Stylize code inside markdown brackets
                                        color = "#e0e0e0";
                                    }
                                }
                            }
                        }
                    }

                    // Auto Scroll to bottom on items added
                    onCountChanged: {
                        if (!chatPage.isUserScrolling) {
                            chatLog.positionViewAtEnd();
                        }
                    }
                }
            }
        }

        // Chat Input Section
        RowLayout {
            Layout.fillWidth: true
            spacing: 15

            TextField {
                id: messageInput
                placeholderText: "Type queries here..."
                font.family: "Inter"
                font.pixelSize: 13
                Layout.fillWidth: true
                color: "#ffffff"
                background: Rectangle {
                    color: "#0a0b16"
                    border.color: messageInput.activeFocus ? "#00E5FF" : "#1f2438"
                    border.width: 1
                    radius: 8
                }
                onAccepted: sendBtn.clicked()
            }

            GlowButton {
                id: sendBtn
                text: "SEND"
                Layout.preferredWidth: 100
                glowColor: "#00ff88"
                onClicked: {
                    if (messageInput.text.trim() !== "") {
                        chatMessagesModel.append({
                            "role": "user",
                            "message": messageInput.text,
                            "isStreaming": false
                        });
                        chatController.sendMessage(messageInput.text);
                        messageInput.clear();
                    }
                }
            }
        }
    }

    // Connections mapping real-time streams
    Connections {
        target: chatController
        
        function onMessageReceived(role, content) {
            if (role !== "user") {
                chatMessagesModel.append({
                    "role": role,
                    "message": content,
                    "isStreaming": false
                });
            }
        }

        function onGenerationProgress(chunk) {
            // Streams incremental text chunks into the last active message
            var lastIdx = chatMessagesModel.count - 1;
            if (lastIdx >= 0 && chatMessagesModel.get(lastIdx).role === "assistant") {
                var currentText = chatMessagesModel.get(lastIdx).message;
                chatMessagesModel.setProperty(lastIdx, "message", currentText + chunk);
            } else {
                chatMessagesModel.append({
                    "role": "assistant",
                    "message": chunk,
                    "isStreaming": true
                });
            }
            if (!chatPage.isUserScrolling) {
                chatLog.positionViewAtEnd();
            }
        }
    }
}
