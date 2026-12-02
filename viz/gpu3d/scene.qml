import QtQuick
import QtQuick3D
import QtQuick3D.Helpers
import Gpu3D

Item {
    id: root
    property real distance: 320

    View3D {
        id: view
        anchors.fill: parent
        environment: SceneEnvironment {
            clearColor: "#ffffff"
            backgroundMode: SceneEnvironment.Color
            antialiasingMode: SceneEnvironment.MSAA
            antialiasingQuality: SceneEnvironment.High
        }

        Node {
            id: origin
            eulerRotation: Qt.vector3d(-24, 32, 0)  // first seen from above, to one side
            PerspectiveCamera {
                id: camera
                position: Qt.vector3d(0, 0, root.distance)
                clipNear: 5
                clipFar: 5000
                fieldOfView: 40
            }
        }
        // the key light follows the camera so a sphere is never seen from its dark side
        DirectionalLight {
            eulerRotation.x: -25
            eulerRotation.y: -30
            brightness: 1.1
            ambientColor: "#555555"
        }
        DirectionalLight {
            eulerRotation.x: 20
            eulerRotation.y: 150
            brightness: 0.35
        }

        Model {
            geometry: axesGeometry
            materials: PrincipledMaterial {
                lighting: PrincipledMaterial.NoLighting
                vertexColorsEnabled: true
            }
        }
        Model {
            geometry: trailGeometry
            materials: PrincipledMaterial {
                lighting: PrincipledMaterial.NoLighting
                vertexColorsEnabled: true
            }
        }
        Model {
            source: "#Sphere"
            instancing: bodyInstances
            materials: PrincipledMaterial {
                baseColor: "#ffffff"
                metalness: 0.0
                roughness: 0.45
            }
        }
        BodyInstances { id: bodyInstances; objectName: "bodies" }
        LineGeometry { id: trailGeometry; objectName: "trails" }
        LineGeometry { id: axesGeometry; objectName: "axes" }
    }

    OrbitCameraController {
        id: orbitController
        anchors.fill: parent
        origin: origin
        camera: camera
    }
}
