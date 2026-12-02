import QtQuick
import QtQuick3D
import QtQuick3D.Helpers
import Gpu3D

// The GPU view's scene (viz/gpu3d/view.py feeds it). A pale sky over a ground disc that melts into
// its colour at the rim; a warm key light from above and to one side casting soft shadows, a cool fill and a rim
// light from behind; filmic tone mapping, ambient occlusion where spheres meet the ground, and a
// light fog with depth (aerial perspective). Bodies are glossy dielectric spheres; their paths,
// the lines dropped from them to the ground and the axes are lines; each body's name is a chip
// that follows it on the screen. The colours are viz/theme.py's.
Item {
    id: root
    property real distance: 340
    property var labels: []  // [{name, x, y, z, r, colour}], set by the view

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
            aoEnabled: true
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
            eulerRotation: Qt.vector3d(-24, 32, 0)  // first seen from above, to one side
            PerspectiveCamera {
                id: camera
                position: Qt.vector3d(0, 0, root.distance)
                clipNear: 5
                clipFar: 5000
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
        Model {
            geometry: trailGeometry
            castsShadows: false
            materials: PrincipledMaterial {
                lighting: PrincipledMaterial.NoLighting
                vertexColorsEnabled: true
                alphaMode: PrincipledMaterial.Blend
            }
        }
        Model {
            source: "#Sphere"
            instancing: bodyInstances
            castsShadows: true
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
        BodyInstances { id: bodyInstances; objectName: "bodies" }
        LineGeometry { id: trailGeometry; objectName: "trails" }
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
                camera.scenePosition; origin.eulerRotation; camera.position; view.width; view.height
                return view.mapFrom3DScene(Qt.vector3d(modelData.x, modelData.y, modelData.z))
            }
            visible: spot.z > 0
            x: spot.x + 10
            y: spot.y - height - 6
            width: tag.implicitWidth + 24
            height: tag.implicitHeight + 6
            radius: 4
            color: "#f0ffffff"
            border.color: "#e3e6eb"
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
                color: "#15181d"
                font.pixelSize: 12
            }
        }
    }

    OrbitCameraController {
        id: orbitController
        anchors.fill: parent
        origin: origin
        camera: camera
    }
}
