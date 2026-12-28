import * as THREE from 'three'

const app = document.querySelector<HTMLDivElement>('#app')!
const caption = document.querySelector<HTMLDivElement>('#caption')!
const scene = new THREE.Scene()
scene.background = new THREE.Color('#67d7ff')
scene.fog = new THREE.Fog('#67d7ff', 12, 30)

const camera = new THREE.PerspectiveCamera(42, 9 / 16, 0.1, 100)
camera.position.set(0, 3.8, 9)

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
renderer.setPixelRatio(1)
renderer.setSize(1080, 1920)
renderer.shadowMap.enabled = true
renderer.shadowMap.type = THREE.PCFSoftShadowMap
renderer.outputColorSpace = THREE.SRGBColorSpace
app.appendChild(renderer.domElement)

scene.add(new THREE.HemisphereLight('#dffcff', '#3e4e45', 2.5))
const sun = new THREE.DirectionalLight('#fff6b8', 3.6)
sun.position.set(-7, 12, 8)
sun.castShadow = true
sun.shadow.mapSize.set(2048, 2048)
sun.shadow.camera.left = -12
sun.shadow.camera.right = 12
sun.shadow.camera.top = 12
sun.shadow.camera.bottom = -12
scene.add(sun)

const mat = (color: string) => new THREE.MeshStandardMaterial({ color, flatShading: true, roughness: .72 })

function mesh(geometry: THREE.BufferGeometry, material: THREE.Material, position: [number,number,number], parent: THREE.Object3D) {
  const item = new THREE.Mesh(geometry, material)
  item.position.set(...position)
  item.castShadow = true
  item.receiveShadow = true
  parent.add(item)
  return item
}

function makeHallway() {
  mesh(new THREE.BoxGeometry(12, .12, 34), mat('#f4c95d'), [0, -.06, 0], scene)
  mesh(new THREE.BoxGeometry(.18, 6.2, 34), mat('#65b9ce'), [-6, 3.1, 0], scene)
  mesh(new THREE.BoxGeometry(.18, 6.2, 34), mat('#ff8f70'), [6, 3.1, 0], scene)
  for (let z = -14; z <= 14; z += 4) {
    mesh(new THREE.BoxGeometry(.12, 5.8, .14), mat('#ffffff'), [-5.86, 2.9, z], scene)
    mesh(new THREE.BoxGeometry(.12, 5.8, .14), mat('#ffffff'), [5.86, 2.9, z], scene)
    for (const side of [-1, 1]) {
      mesh(new THREE.BoxGeometry(.08, 1.25, 1.7), mat('#246b87'), [side * 5.72, 3.25, z + 1], scene)
      mesh(new THREE.BoxGeometry(.03, .8, 1.25), mat('#baf7ff'), [side * 5.64, 3.25, z + 1], scene)
    }
  }
  for (let z = -14; z < 14; z += 2) mesh(new THREE.BoxGeometry(11.7, .02, .08), mat('#fff1a6'), [0, .02, z], scene)
  for (const side of [-1, 1]) {
    for (let z = -13; z <= 13; z += 2.1) {
      const locker = mesh(new THREE.BoxGeometry(.9, 2.4, 1.55), mat(side < 0 ? '#50b56f' : '#7e86dc'), [side * 5.05, 1.2, z], scene)
      locker.rotation.y = side < 0 ? Math.PI / 2 : -Math.PI / 2
    }
  }
  mesh(new THREE.BoxGeometry(3.1, .12, .55), mat('#f1db88'), [0, 5.05, 2], scene)
  for (let z = -12; z <= 12; z += 6) mesh(new THREE.BoxGeometry(2.6, .08, .7), new THREE.MeshBasicMaterial({ color:'#fff8d8' }), [0, 5.62, z], scene)
}
makeHallway()

interface Rig {
  root: THREE.Group
  head: THREE.Group
  mouth: THREE.Mesh
  leftArm: THREE.Group
  rightArm: THREE.Group
  leftLeg: THREE.Group
  rightLeg: THREE.Group
  leftHand: THREE.Mesh
  rightHand: THREE.Mesh
  eyebrows: THREE.Mesh[]
}

function makeCharacter(primary: string, pants: string, hair: string, skin: string, x: number, z: number, scale = 1, shirtNumber = false): Rig {
  const root = new THREE.Group()
  root.position.set(x, 0, z)
  root.scale.setScalar(scale)
  scene.add(root)

  const pelvis = new THREE.Group(); root.add(pelvis)
  mesh(new THREE.BoxGeometry(.86, .75, .48), mat(primary), [0, 1.55, 0], pelvis)
  mesh(new THREE.CylinderGeometry(.34, .42, .42, 6), mat(pants), [0, 1.05, 0], pelvis)

  if (shirtNumber) {
    const canvas = document.createElement('canvas')
    canvas.width = 256
    canvas.height = 256
    const context = canvas.getContext('2d')!
    context.clearRect(0, 0, 256, 256)
    context.fillStyle = '#ffffff'
    context.strokeStyle = '#101820'
    context.lineWidth = 18
    context.font = '900 142px Arial'
    context.textAlign = 'center'
    context.textBaseline = 'middle'
    context.strokeText('67', 128, 128)
    context.fillText('67', 128, 128)
    const texture = new THREE.CanvasTexture(canvas)
    texture.colorSpace = THREE.SRGBColorSpace
    const number = mesh(new THREE.PlaneGeometry(.58, .58), new THREE.MeshBasicMaterial({ map:texture, transparent:true }), [0, 1.55, .245], pelvis)
    number.renderOrder = 5
  }

  const neck = new THREE.Group(); neck.position.set(0, 2.02, 0); root.add(neck)
  mesh(new THREE.CylinderGeometry(.16, .18, .28, 6), mat(skin), [0, 0, 0], neck)
  const head = new THREE.Group(); head.position.set(0, .55, 0); neck.add(head)
  mesh(new THREE.DodecahedronGeometry(.48, 1), mat(skin), [0, 0, 0], head)
  mesh(new THREE.DodecahedronGeometry(.51, 1), mat(hair), [0, .28, -.04], head)

  const leftArm = new THREE.Group(); leftArm.position.set(-.62, 1.72, 0); root.add(leftArm)
  mesh(new THREE.CapsuleGeometry(.13, .48, 3, 6), mat(primary), [0, -.32, 0], leftArm)
  const leftForearm = new THREE.Group(); leftForearm.position.set(0, -.62, 0); leftArm.add(leftForearm)
  mesh(new THREE.CapsuleGeometry(.115, .38, 3, 6), mat(skin), [0, -.25, 0], leftForearm)
  const leftHand = mesh(new THREE.DodecahedronGeometry(.16, 0), mat(skin), [0, -.58, 0], leftForearm)

  const rightArm = new THREE.Group(); rightArm.position.set(.62, 1.72, 0); root.add(rightArm)
  mesh(new THREE.CapsuleGeometry(.13, .48, 3, 6), mat(primary), [0, -.32, 0], rightArm)
  const rightForearm = new THREE.Group(); rightForearm.position.set(0, -.62, 0); rightArm.add(rightForearm)
  mesh(new THREE.CapsuleGeometry(.115, .38, 3, 6), mat(skin), [0, -.25, 0], rightForearm)
  const rightHand = mesh(new THREE.DodecahedronGeometry(.16, 0), mat(skin), [0, -.58, 0], rightForearm)

  const leftLeg = new THREE.Group(); leftLeg.position.set(-.28, 1.05, 0); root.add(leftLeg)
  mesh(new THREE.CapsuleGeometry(.16, .62, 3, 6), mat(pants), [0, -.42, 0], leftLeg)
  const leftFoot = new THREE.Group(); leftFoot.position.set(0, -.92, .05); leftLeg.add(leftFoot)
  mesh(new THREE.BoxGeometry(.35, .22, .62), mat('#242d32'), [0, -.02, .12], leftFoot)

  const rightLeg = new THREE.Group(); rightLeg.position.set(.28, 1.05, 0); root.add(rightLeg)
  mesh(new THREE.CapsuleGeometry(.16, .62, 3, 6), mat(pants), [0, -.42, 0], rightLeg)
  const rightFoot = new THREE.Group(); rightFoot.position.set(0, -.92, .05); rightLeg.add(rightFoot)
  mesh(new THREE.BoxGeometry(.35, .22, .62), mat('#242d32'), [0, -.02, .12], rightFoot)

  mesh(new THREE.SphereGeometry(.055, 8, 6), mat('#162126'), [-.16, .12, .43], head)
  mesh(new THREE.SphereGeometry(.055, 8, 6), mat('#162126'), [.16, .12, .43], head)
  const leftEyebrow = mesh(new THREE.BoxGeometry(.25, .045, .04), mat(hair), [-.16, .30, .45], head)
  const rightEyebrow = mesh(new THREE.BoxGeometry(.25, .045, .04), mat(hair), [.16, .30, .45], head)
  const mouth = mesh(new THREE.BoxGeometry(.25, .055, .035), mat('#7a3038'), [0, -.17, .46], head)

  return { root, head, mouth, leftArm, rightArm, leftLeg, rightLeg, leftHand, rightHand, eyebrows:[leftEyebrow,rightEyebrow] }
}

const sixtySeven = makeCharacter('#ff3b30', '#263e58', '#2a2522', '#d4a66f', -1.3, 4.5, 1.08, true)
const friend = makeCharacter('#63c6ca', '#4b5d72', '#603d29', '#b87d56', 1.7, -1.5, .92)
sixtySeven.root.rotation.y = Math.PI
friend.root.rotation.y = -Math.PI

let frameTime = 0
let targetCaption = ''

function smoothReset(rig: Rig) {
  rig.leftArm.rotation.set(0,0,.12)
  rig.rightArm.rotation.set(0,0,-.12)
  rig.leftLeg.rotation.x = 0
  rig.rightLeg.rotation.x = 0
  rig.head.rotation.set(0,0,0)
  rig.mouth.scale.set(1,1,1)
  rig.eyebrows.forEach(b => b.rotation.z = 0)
}

function walk(rig: Rig, t: number, speed = 1) {
  const swing = Math.sin(t * 8 * speed) * .55
  rig.leftLeg.rotation.x = swing
  rig.rightLeg.rotation.x = -swing
  rig.leftArm.rotation.x = -swing * .65
  rig.rightArm.rotation.x = swing * .65
  rig.root.position.y = Math.abs(Math.sin(t * 8 * speed)) * .055
}

function setCaption(text: string) { if (caption.textContent !== text) caption.textContent = text }

function update(time: number) {
  frameTime = time
  smoothReset(sixtySeven)
  smoothReset(friend)

  const clips = [
    [1.2,'67, hold the hallway!'], [1.1,'The door just opened by itself.'], [1.5,'Nobody is behind me, right?'],
    [0.9,'Don’t say what I think you’re saying.'], [1.8,'THREE…'], [0.7,'SIX…'], [0.8,'SEVEN!'],
    [1.6,'Why would the principal know memes?'], [1.2,'I taught him.'], [1.1,'That makes zero sense.'],
    [1.7,'It makes exactly 67 sense.'], [1.0,'The lockers are moving.'], [1.5,'That is a jump cut.'],
    [1.3,'A what cut?'], [1.8,'THEY CUT THE CEILING!'], [0.8,'He points?'], [1.2,'I point.'],
    [1.1,'He runs.'], [1.7,'Not again!'], [0.9,'67 OUT!'], [1.4,'*dramatic hallway silence*'], [1.7,'No. Way.'], [1.6,'END FRAME — 67']
  ]
  let elapsed = 0
  let clipIndex = 0
  let local = 0
  for (let i = 0; i < clips.length; i++) {
    const duration = Number(clips[i][0])
    if (time >= elapsed && time < elapsed + duration) { clipIndex = i; local = time - elapsed; break }
    elapsed += duration
  }
  if (time >= 30) { clipIndex = clips.length - 1; local = 1 }
  const duration = Number(clips[clipIndex][0])
  setCaption(String(clips[clipIndex][1]))

  const progress = Math.min(1, local / duration)
  if (clipIndex < 3) {
    sixtySeven.root.position.set(-1.5 + progress * .6, 0, 8 - progress * 4)
    walk(sixtySeven, time, 1.2)
  } else if (clipIndex < 12) {
    sixtySeven.root.position.set(-.8, 0, 3.8)
    friend.root.position.set(1.7, 0, 1.2)
    walk(sixtySeven, time, .28)
  } else if (clipIndex < 18) {
    sixtySeven.root.position.set(-1.1, 0, 3)
    sixtySeven.rightArm.rotation.z = -2.35
    sixtySeven.rightArm.rotation.x = -.2
    sixtySeven.eyebrows.forEach((b,i) => b.rotation.z = i === 0 ? -.18 : .18)
  } else {
    friend.root.position.set(1.7 - progress * 5.5, 0, 1.2 - progress * 5)
    friend.root.rotation.y = Math.PI
    walk(friend, time, 1.8)
  }

  const sixtyTalks = [0,2,4,5,6,8,10,12,14,16,18,19,21].includes(clipIndex)
  if (sixtyTalks) {
    sixtySeven.mouth.scale.y = .5 + Math.abs(Math.sin(time * 24)) * 2.3
    sixtySeven.head.rotation.y = Math.sin(time * 3) * .10
    sixtySeven.rightArm.rotation.z = -.12 - Math.sin(time * 4) * .16
  } else {
    friend.mouth.scale.y = .5 + Math.abs(Math.sin(time * 20)) * 2.1
    friend.head.rotation.y = -.12 + Math.sin(time * 2.8) * .12
  }

  let pos = new THREE.Vector3(), look = new THREE.Vector3()
  if (clipIndex % 5 === 0) { pos.set(-3.8, 2.8, 7); look.set(-.8, 1.35, 3) }
  else if (clipIndex % 5 === 1) { pos.set(3.8, 3.2, 5.5); look.set(.8, 1.35, 2) }
  else if (clipIndex % 5 === 2) { pos.set(0, 1.9, 5.2); look.set(0, 1.45, 2.8) }
  else if (clipIndex % 5 === 3) { pos.set(-2.2, 4.2, 8); look.set(-1, 1.1, 1) }
  else { pos.set(2.5, 2.4, 4.2); look.set(1.2, 1.35, 1) }
  camera.position.lerp(pos, .18)
  camera.lookAt(look)
  renderer.render(scene, camera)
}

declare global { interface Window { setRenderTime: (time: number) => void } }
window.setRenderTime = update
update(0)
