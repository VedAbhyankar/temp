import QtQuick
import QtQuick3D
import QtQuick3D.Helpers
import Gpu3D

// The GPU view's scene (viz/gpu3d/view.py feeds it, and turns its camera: the view keeps the
// camera's target, its angles and its distance, eases them, and sets them here). A pale sky over a
// ground disc that melts into its colour at the rim; a warm key light from above and to one side
// casting soft shadows, a cool fill and a rim light from behind; ambient occlusion where spheres
// meet the ground, and a light fog with depth (aerial perspective). Bodies are glossy dielectric
// spheres; their paths are ribbons that face the eye and fade with age (trail.vert); their
// vectors are lit shafts and heads; the lines dropped from them to the ground and the axes are thin lines. Each body's
// name is a chip that follows it on the screen, and the chosen body wears a ring in the accent
// colour. The colours are viz/theme.py's.
Item {
    id: root
    property vector3d target: Qt.vector3d(0, 0, 0)  // what the camera looks at, scene units
    property real yaw: 32  // degrees, about the vertical
    property real pitch: -24  // degrees, below the horizon
    property real distance: 340  // from the target to the eye
    property var labels: []  // [{name, x, y, z, colour}], set by the view
    property var selection: ({"on": false, "x": 0, "y": 0, "z": 0, "radius": 1})
    property var legend: []  // [{colour, text}], the vector arrows' key
    property real trailHalf: 0.9  // a path's half-width, scene units
    property real trailTail: 0  // the number of the oldest sample drawn
    property real trailHead: 1  // the number of the newest
    property bool crowd: false  // many bodies: the costly effects (occlusion, shadows) are left out
    property color accent: "#2458e6"
    property color paper: "#ffffff"
    property color ink: "#15181d"
    property color line: "#e3e6eb"
    readonly property real pixelSize: 2 * Math.tan(Math.PI / 180 * camera.fieldOfView / 2) / Math.max(1, view.height)

    function project(x, y, z) { return view.mapFrom3DScene(Qt.vector3d(x, y, z)) }

    View3D {
        id: view
        anchors.fill: parent
        camera: camera
        environment: ExtendedSceneEnvironment {
            backgroundMode: SceneEnvironment.Color
            clearColor: "#f1f4f8"  // the horizon's colour, which the ground and the fog fade into
            antialiasingMode: SceneEnvironment.MSAA
            antialiasingQuality: SceneEnvironment.VeryHigh
            specularAAEnabled: true
            tonemapMode: SceneEnvironment.TonemapModeLinear
            aoEnabled: !root.crowd
            aoStrength: 55
            aoDistance: 9
            aoSoftness: 40
            aoSampleRate: 3
            fog: Fog {
                enabled: true
                color: "#f1f4f8"
                density: 0.4
                depthEnabled: true
                depthNear: root.distance * 1.3
                depthFar: root.distance * 4.5
                depthCurve: 1.2
            }
        }

        Node {
            id: origin
            position: root.target
            eulerRotation: Qt.vector3d(root.pitch, root.yaw, 0)
            PerspectiveCamera {
                id: camera
                position: Qt.vector3d(0, 0, root.distance)
                clipNear: Math.max(0.5, root.distance * 0.02)
                clipFar: root.distance * 14 + 600
                fieldOfView: 38
            }
        }

        DirectionalLight {  // the key: warm, high, casting soft shadows
            eulerRotation: Qt.vector3d(-58, -38, 0)
            color: "#fff4e4"
            brightness: 0.95
            ambientColor: "#3a3d44"
            castsShadow: true
            shadowMapQuality: Light.ShadowMapQualityVeryHigh
            shadowFactor: 60
            shadowMapFar: 1600
            shadowBias: 8
            pcfFactor: 4
            softShadowQuality: Light.PCF16
        }
        DirectionalLight {  // the fill: cool, low, from the other side
            eulerRotation: Qt.vector3d(-18, 140, 0)
            color: "#dfe8ff"
            brightness: 0.38
        }
        DirectionalLight {  // the rim: from behind and above, a bright edge on each sphere
            eulerRotation: Qt.vector3d(-30, 200, 0)
            color: "#ffffff"
            brightness: 0.45
        }

        Model {
            geometry: groundGeometry
            castsShadows: false
            receivesShadows: true
            materials: PrincipledMaterial {
                baseColor: "#ffffff"
                vertexColorsEnabled: true
                roughness: 1.0
                metalness: 0.0
                specularAmount: 0.0
                fresnelPower: 0.0
                alphaMode: PrincipledMaterial.Blend
                cullMode: Material.NoCulling
            }
        }
        Model {
            geometry: gridGeometry
            castsShadows: false
            receivesShadows: false
            materials: PrincipledMaterial {
                lighting: PrincipledMaterial.NoLighting
                vertexColorsEnabled: true
                alphaMode: PrincipledMaterial.Blend
            }
        }
        Model {
            geometry: axesGeometry
            castsShadows: false
            materials: PrincipledMaterial {
                lighting: PrincipledMaterial.NoLighting
                vertexColorsEnabled: true
                alphaMode: PrincipledMaterial.Blend
            }
        }
        Model {
            geometry: dropGeometry
            castsShadows: false
            materials: PrincipledMaterial {
                lighting: PrincipledMaterial.NoLighting
                vertexColorsEnabled: true
                alphaMode: PrincipledMaterial.Blend
            }
        }
        Model {  // the paths: ribbons facing the eye, fading with age
            geometry: trailGeometry
            castsShadows: false
            receivesShadows: false
            depthBias: 2
            materials: CustomMaterial {
                shadingMode: CustomMaterial.Shaded
                sourceBlend: CustomMaterial.SrcAlpha
                destinationBlend: CustomMaterial.OneMinusSrcAlpha
                cullMode: Material.NoCulling
                depthDrawMode: Material.NeverDepthDraw
                vertexShader: "trail.vert"
                fragmentShader: "trail.frag"
                property real uHalf: root.trailHalf
                property real uPixels: 2.0 * root.pixelSize
                property real uTail: root.trailTail
                property real uHead: root.trailHead
                property real uLeast: 0.12
                property real uCurve: 1.7
            }
        }
        Model {
            source: "#Sphere"
            instancing: bodyInstances
            castsShadows: !root.crowd
            receivesShadows: true
            materials: PrincipledMaterial {
                baseColor: "#ffffff"
                metalness: 0.0
                roughness: 0.26
                specularAmount: 0.7
                clearcoatAmount: 0.35
                clearcoatRoughnessAmount: 0.08
            }
        }
        Model {  // the vectors' shafts
            source: "#Cylinder"
            instancing: shaftInstances
            castsShadows: !root.crowd
            receivesShadows: false
            materials: PrincipledMaterial {
                baseColor: "#ffffff"
                metalness: 0.0
                roughness: 0.45
                specularAmount: 0.4
            }
        }
        Model {  // and their heads
            source: "#Cone"
            instancing: headInstances
            castsShadows: !root.crowd
            receivesShadows: false
            materials: PrincipledMaterial {
                baseColor: "#ffffff"
                metalness: 0.0
                roughness: 0.4
                specularAmount: 0.5
            }
        }
        BodyInstances { id: bodyInstances; objectName: "bodies" }
        ArrowInstances { id: shaftInstances; objectName: "shafts" }
        ArrowInstances { id: headInstances; objectName: "heads" }
        TrailGeometry { id: trailGeometry; objectName: "trails" }
        LineGeometry { id: axesGeometry; objectName: "axes" }
        LineGeometry { id: gridGeometry; objectName: "grid" }
        LineGeometry { id: dropGeometry; objectName: "drops" }
        GroundGeometry { id: groundGeometry; objectName: "ground" }
    }

    Repeater {  // each body's name on a chip beside it, kept in place as the camera turns
        model: root.labels
        delegate: Rectangle {
            required property var modelData
            readonly property vector3d spot: {
                camera.scenePosition; origin.eulerRotation; origin.position; root.distance; view.width; view.height
                return view.mapFrom3DScene(Qt.vector3d(modelData.x, modelData.y, modelData.z))
            }
            visible: spot.z > 0
            x: spot.x + 10
            y: spot.y - height - 6
            width: tag.implicitWidth + 24
            height: tag.implicitHeight + 6
            radius: 4
            color: "#f0ffffff"
            border.color: root.line
            Rectangle {  // the body's colour, a dot at the chip's start
                width: 6; height: 6; radius: 3
                x: 6; anchors.verticalCenter: parent.verticalCenter
                color: modelData.colour
            }
            Text {
                id: tag
                x: 16
                anchors.verticalCenter: parent.verticalCenter
                text: modelData.name
                color: root.ink
                font.pixelSize: 12
            }
        }
    }

    Rectangle {  // the chosen body's ring, in the accent colour
        id: ring
        readonly property vector3d spot: {
            camera.scenePosition; origin.eulerRotation; origin.position; root.distance; view.width; view.height
            return view.mapFrom3DScene(Qt.vector3d(root.selection.x, root.selection.y, root.selection.z))
        }
        readonly property real across: {
            camera.scenePosition; origin.position; root.distance
            const here = camera.scenePosition
            const dx = here.x - root.selection.x, dy = here.y - root.selection.y, dz = here.z - root.selection.z
            const away = Math.max(1e-3, Math.sqrt(dx * dx + dy * dy + dz * dz))
            return root.selection.radius / (away * root.pixelSize)
        }
        visible: root.selection.on && spot.z > 0
        width: 2 * (across + 7)
        height: width
        radius: width / 2
        x: spot.x - width / 2
        y: spot.y - height / 2
        color: "transparent"
        border.width: 2.5
        border.color: root.accent
        antialiasing: true
    }

    Column {  // the vectors' key: one sample of each kind drawn, and what it stands for
        visible: root.legend.length > 0
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.rightMargin: 10
        anchors.topMargin: 44
        spacing: 3
        Repeater {
            model: root.legend
            delegate: Rectangle {
                required property var modelData
                anchors.right: parent.right
                width: key.implicitWidth + 44
                height: key.implicitHeight + 8
                radius: 4
                color: "#f0ffffff"
                border.color: root.line
                Rectangle {
                    x: 8; width: 24; height: 3; radius: 1.5
                    anchors.verticalCenter: parent.verticalCenter
                    color: modelData.colour
                }
                Text {
                    id: key
                    x: 38
                    anchors.verticalCenter: parent.verticalCenter
                    text: modelData.text
                    color: root.ink
                    font.pixelSize: 11
                }
            }
        }
    }
}
