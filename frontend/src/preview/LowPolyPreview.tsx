import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import { useRef } from 'react'
import * as THREE from 'three'

function Character() {
  const group = useRef<THREE.Group>(null)
  useFrame((state) => {
    if (group.current) {
      group.current.position.y = Math.sin(state.clock.elapsedTime * 2) * 0.04
      group.current.rotation.y = Math.sin(state.clock.elapsedTime * 0.5) * 0.12
    }
  })
  return <group ref={group} position={[0, 0, 0]}>
    <mesh position={[0, 1.55, 0]} castShadow><dodecahedronGeometry args={[0.42, 0]} /><meshStandardMaterial color="#d5aa73" flatShading /></mesh>
    <mesh position={[0, 0.72, 0]} castShadow><cylinderGeometry args={[0.48, 0.38, 1.05, 6]} /><meshStandardMaterial color="#69bfc1" flatShading /></mesh>
    <mesh position={[-0.72, 0.72, 0]} rotation={[0, 0, 0.22]} castShadow><capsuleGeometry args={[0.11, 0.7, 3, 6]} /><meshStandardMaterial color="#d5aa73" flatShading /></mesh>
    <mesh position={[0.72, 0.72, 0]} rotation={[0, 0, -0.22]} castShadow><capsuleGeometry args={[0.11, 0.7, 3, 6]} /><meshStandardMaterial color="#d5aa73" flatShading /></mesh>
    <mesh position={[-0.23, -0.18, 0]} castShadow><boxGeometry args={[0.28, 0.75, 0.28]} /><meshStandardMaterial color="#263e58" flatShading /></mesh>
    <mesh position={[0.23, -0.18, 0]} castShadow><boxGeometry args={[0.28, 0.75, 0.28]} /><meshStandardMaterial color="#263e58" flatShading /></mesh>
    <mesh position={[-0.14, 1.55, 0.39]}><sphereGeometry args={[0.055, 8, 8]} /><meshStandardMaterial color="#172126" /></mesh>
    <mesh position={[0.14, 1.55, 0.39]}><sphereGeometry args={[0.055, 8, 8]} /><meshStandardMaterial color="#172126" /></mesh>
  </group>
}

export default function LowPolyPreview() {
  return <Canvas shadows camera={{ position: [3.8, 2.5, 5], fov: 38 }}>
    <color attach="background" args={["#10191b"]}/>
    <ambientLight intensity={1.2}/>
    <directionalLight position={[4, 7, 5]} intensity={2.4} castShadow />
    <Character />
    <mesh position={[0, -0.58, 0]} receiveShadow><boxGeometry args={[7, 0.12, 5]} /><meshStandardMaterial color="#2a4a43" flatShading /></mesh>
    <gridHelper args={[7, 14, '#49645f', '#263936']} position={[0, -0.51, 0]}/>
    <OrbitControls makeDefault minDistance={4} maxDistance={9}/>
  </Canvas>
}
