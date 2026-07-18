// ZYRON/widgets/ParticleField.qml
import QtQuick 2.15
import QtQuick.Particles 2.0

Item {
    id: particleContainer
    anchors.fill: parent
    property bool performanceMode: false // Bound to settings config (reduces particle density)

    ParticleSystem {
        id: sys
        anchors.fill: parent
    }

    ImageParticle {
        system: sys
        source: "qrc:///assets/icons/particle.png" // Fallback to custom vector shape or standard dots if offline
        color: "#2FDFFF"
        colorVariation: 0.2
        opacity: 0.3
    }

    Emitter {
        system: sys
        anchors.fill: parent
        emitRate: particleContainer.performanceMode ? 10 : 35
        lifeSpan: 6000
        lifeSpanVariation: 2000
        size: 8
        sizeVariation: 4

        velocity: AngleDirection {
            angle: 270 // Drift upward
            angleVariation: 30
            magnitude: 15
            magnitudeVariation: 5
        }
    }
}
