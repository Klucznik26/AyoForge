import QtQuick

Item {
    id: root
    property var cards: []
    property var pendingCards: []
    property var incomingCards: []
    property bool animateRequest: false
    property int requestSerial: 0
    onRequestSerialChanged: setCards(incomingCards, animateRequest)
    property color accent: "#72d4b8"
    property real fold: 0
    property real toss: 0
    property bool shuffling: shuffle.running
    signal sortRequested()
    signal stepRequested(int delta)

    function setCards(value, animated) {
        if (shuffle.running) {
            shuffle.stop()
            fold = 0
            toss = 0
        }
        if (animated && cards.length > 1) {
            pendingCards = value
            shuffle.start()
        } else {
            cards = value
        }
    }

    SequentialAnimation {
        id: shuffle
        NumberAnimation { target: root; property: "fold"; to: 1; duration: 180; easing.type: Easing.InCubic }
        NumberAnimation { target: root; property: "toss"; to: 1; duration: 200; easing.type: Easing.InOutSine }
        ScriptAction { script: { root.cards = root.pendingCards; root.toss = 0 } }
        NumberAnimation { target: root; property: "fold"; to: 0; duration: 300; easing.type: Easing.OutCubic }
    }

    property real cardHeight: Math.max(12, Math.min(height * 0.72, width * 0.36, 112))
    property real cardWidth: cardHeight * 0.74
    property real spread: Math.max(0, Math.min(cardWidth * 0.48, (width - cardWidth - 14) / 5))

    Repeater {
        model: 5
        delegate: Item {
            id: card
            required property int index
            property var entry: root.cards[index] || null
            property bool selected: entry !== null && entry.selected
            property real offset: entry !== null ? entry.offset : 0
            visible: entry !== null
            width: root.cardWidth
            height: root.cardHeight
            x: (root.width-width)/2 + offset*root.spread*(1-root.fold)
               + Math.sin(root.toss*Math.PI)*offset*width*0.31
            y: (root.height-height)/2 + height*0.10
               + Math.abs(offset)*height*0.035*(1-root.fold)
               - (selected ? height*0.24*(1-root.fold) : 0)
               + Math.sin(root.toss*Math.PI*2+index)*root.fold*root.toss*height*0.12
            rotation: offset*13*(1-root.fold) + Math.sin(root.toss*Math.PI)*offset*17
            z: selected ? 20 : 10-Math.abs(offset)
            scale: 1 - 0.04*Math.abs(offset)*(1-root.fold)
            Behavior on y {
                enabled: !root.shuffling
                NumberAnimation { duration: 140; easing.type: Easing.OutCubic }
            }
            Rectangle {
                x: 2; y: 3
                width: parent.width; height: parent.height
                color: "#70000000"; radius: 5
            }
            Rectangle {
                anchors.fill: parent
                radius: 4
                color: "#b7bec4"
                border.width: card.selected ? 2 : 1
                border.color: card.selected ? root.accent : "#d0d5da"
            }
            Rectangle {
                anchors.fill: parent
                anchors.margins: 4
                color: "#182423"
                radius: 1
                clip: true
                Image {
                    anchors.fill: parent
                    source: card.entry !== null ? card.entry.url : ""
                    fillMode: Image.PreserveAspectFit
                    sourceSize.width: 180
                    sourceSize.height: 240
                    asynchronous: true
                    cache: false
                    autoTransform: true
                    smooth: true
                }
            }
        }
    }
    MouseArea {
        anchors.fill: parent
        z: 100
        cursorShape: root.shuffling ? Qt.ArrowCursor : Qt.PointingHandCursor
        onClicked: if (!root.shuffling) root.sortRequested()
        onWheel: function(wheel) {
            if (!root.shuffling && wheel.angleDelta.y !== 0) {
                root.stepRequested(wheel.angleDelta.y > 0 ? -1 : 1)
            }
            wheel.accepted = true
        }
    }
}
