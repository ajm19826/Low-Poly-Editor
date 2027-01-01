import * as THREE from 'three'

type PlanCharacter = {
  character_id: string
  name?: string
  voice?: string
  appearance?: { clothing?: string; hair?: string; species?: string }
}
type PlanScene = {
  scene_id: string
  duration: number
  environment: string
  lighting: string
  camera: { shot: string; movement: string }
  characters: Array<{ character_id: string; position: number[]; action: string; expression: string; dialogue: string }>
  narration?: string
  caption?: string
  props?: string[]
  visual_metaphor?: string
}
type RenderPlan = { title?: string; music_mood?: string; characters?: PlanCharacter[]; scenes?: PlanScene[] }

const app = document.querySelector<HTMLDivElement>('#app')!
const captionElement = document.querySelector<HTMLDivElement>('#caption')!
let plan: RenderPlan = {
  title: 'Local video',
  characters: [
    { character_id: 'hero', name: 'Hero', appearance: { clothing: 'coral', hair: 'short' } },
  ],
  scenes: [{ scene_id: 'scene_001', duration: 30, environment: 'school_classroom', lighting: 'bright_daylight', camera: { shot: 'medium', movement: 'slow_push_in' }, characters: [{ character_id: 'hero', position: [0, 0, 2], action: 'talking', expression: 'welcoming', dialogue: 'Your story will appear here.' }] }],
}

const scene = new THREE.Scene()
scene.background = new THREE.Color('#91c9d8')
scene.fog = new THREE.Fog('#91c9d8', 14, 36)
const camera = new THREE.PerspectiveCamera(42, 9 / 16, 0.1, 100)
camera.position.set(0, 3.8, 9)

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
renderer.setPixelRatio(1)
renderer.setSize(1080, 1920)
renderer.shadowMap.enabled = true
renderer.shadowMap.type = THREE.PCFSoftShadowMap
renderer.outputColorSpace = THREE.SRGBColorSpace
app.appendChild(renderer.domElement)

scene.add(new THREE.HemisphereLight('#e8ffff', '#44584a', 2.4))
const sun = new THREE.DirectionalLight('#fff3c4', 3.2)
sun.position.set(-7, 12, 8)
sun.castShadow = true
sun.shadow.mapSize.set(1024, 1024)
sun.shadow.camera.left = -12
sun.shadow.camera.right = 12
sun.shadow.camera.top = 12
sun.shadow.camera.bottom = -12
scene.add(sun)

const mat = (color: string) => new THREE.MeshStandardMaterial({ color, flatShading: true, roughness: .72 })
function mesh(geometry: THREE.BufferGeometry, material: THREE.Material, position: [number, number, number], parent: THREE.Object3D) {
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
    for (const side of [-1, 1]) {
      mesh(new THREE.BoxGeometry(.08, 1.25, 1.7), mat('#246b87'), [side * 5.72, 3.25, z + 1], scene)
      mesh(new THREE.BoxGeometry(.03, .8, 1.25), mat('#baf7ff'), [side * 5.64, 3.25, z + 1], scene)
    }
  }
  for (let z = -13; z <= 13; z += 2.1) {
    for (const side of [-1, 1]) {
      const locker = mesh(new THREE.BoxGeometry(.9, 2.4, 1.55), mat(side < 0 ? '#50b56f' : '#7e86dc'), [side * 5.05, 1.2, z], scene)
      locker.rotation.y = side < 0 ? Math.PI / 2 : -Math.PI / 2
    }
  }
}

function makeEnvironment(environment: string) {
  const palette: Record<string, [string, string, string]> = {
    city_street: ['#8197ad', '#697d69', '#b4a96f'],
    school_classroom: ['#e9d79e', '#58a5a9', '#a66c50'],
    school_hallway: ['#7bc9d8', '#65b9ce', '#f4c95d'],
    park: ['#91c99a', '#5f9c58', '#b9a56c'],
    office: ['#a8bdc8', '#718fa3', '#d3c1a2'],
    residential_neighborhood: ['#8fc3cf', '#74a66b', '#d7b38a'],
    restaurant: ['#bd6d55', '#edb65e', '#5f7d69'],
    science_museum: ['#4f6f7d', '#88c4c9', '#d4b46b'],
  }
  const colors = palette[environment] || palette.residential_neighborhood
  const skyCanvas = document.createElement('canvas')
  skyCanvas.width = 64
  skyCanvas.height = 512
  const skyContext = skyCanvas.getContext('2d')!
  const gradient = skyContext.createLinearGradient(0, 0, 0, 512)
  if (environment.includes('evening') || environment === 'residential_neighborhood') {
    gradient.addColorStop(0, '#7186a6')
    gradient.addColorStop(.48, '#d79578')
    gradient.addColorStop(.75, '#f2c28b')
    gradient.addColorStop(1, '#efe2b6')
  } else {
    gradient.addColorStop(0, '#77a9c9')
    gradient.addColorStop(.72, '#b9d9d6')
    gradient.addColorStop(1, '#e9d79e')
  }
  skyContext.fillStyle = gradient
  skyContext.fillRect(0, 0, 64, 512)
  const skyTexture = new THREE.CanvasTexture(skyCanvas)
  skyTexture.colorSpace = THREE.SRGBColorSpace
  scene.background = skyTexture
  scene.fog = new THREE.Fog(colors[0], 12, 32)
  if (environment.includes('hallway') || environment.includes('school')) {
    makeHallway()
  } else {
    mesh(new THREE.PlaneGeometry(34, 34), mat(colors[1]), [0, -.02, 0], scene).rotation.x = -Math.PI / 2
    if (environment === 'residential_neighborhood' || environment === 'city_street' || environment === 'park') {
      const road = mesh(new THREE.PlaneGeometry(34, 12), mat('#5d6262'), [0, .01, 5], scene)
      road.rotation.x = -Math.PI / 2
      for (let z = 1; z < 10; z += 4) {
        mesh(new THREE.BoxGeometry(.12, .01, 1.8), mat('#d9d1a5'), [0, .025, z], scene)
      }
      mesh(new THREE.PlaneGeometry(34, 3.2), mat('#9a9d8e'), [0, .03, -2.2], scene).rotation.x = -Math.PI / 2
      mesh(new THREE.PlaneGeometry(34, 3.2), mat('#b0a991'), [0, .03, -5.2], scene).rotation.x = -Math.PI / 2
      for (const side of [-1, 1]) {
        for (let x = -11; x <= 11; x += 7) {
          const house = new THREE.Group()
          house.position.set(x, 0, side < 0 ? -10 : 12)
          scene.add(house)
          const wallColor = side < 0 ? '#9e4f3d' : '#d6a76a'
          mesh(new THREE.BoxGeometry(5.2, 3.2, 4.2), mat(wallColor), [0, 1.6, 0], house)
          mesh(new THREE.ConeGeometry(4.0, 2.2, 4), mat('#5f3027'), [0, 4.0, 0], house).rotation.y = Math.PI / 4
          mesh(new THREE.BoxGeometry(1.2, 2.1, .18), mat('#5b2e24'), [0, 1.05, 2.12], house)
          for (const wx of [-1.7, 1.7]) {
            mesh(new THREE.BoxGeometry(1.15, 1.25, .12), mat('#aee4ed'), [wx, 1.9, 2.13], house)
            mesh(new THREE.BoxGeometry(.06, 1.25, .15), mat('#f4eee0'), [wx, 1.9, 2.18], house)
          }
          mesh(new THREE.BoxGeometry(.12, 3.2, .12), mat('#704d35'), [side * 3.2, 1.6, 2.1], house)
          for (let tx = -2.2; tx <= 2.2; tx += 1.1) {
            mesh(new THREE.ConeGeometry(.55, 1.8, 7), mat('#3f7a48'), [tx, .9, 2.8], house)
          }
        }
      }
      for (let x = -12; x <= 12; x += 4) {
        mesh(new THREE.CylinderGeometry(.12, .16, 4.4, 7), mat('#55483a'), [x, 2.2, 7.5], scene)
        mesh(new THREE.SphereGeometry(.95, 8, 6), mat('#4f7a43'), [x, 5.0, 7.5], scene)
        mesh(new THREE.CylinderGeometry(.09, .09, 3.8, 6), mat('#3e4a4d'), [x, 1.9, -7.5], scene)
        mesh(new THREE.SphereGeometry(.32, 8, 6), mat('#ffd75a'), [x, 3.9, -7.5], scene)
      }
    } else if (environment === 'office') {
      for (const x of [-4, 0, 4]) {
        mesh(new THREE.BoxGeometry(2.6, .18, 1.2), mat('#d8c49a'), [x, 1.1, 1], scene)
        mesh(new THREE.BoxGeometry(.12, 1.1, .12), mat('#4e5a60'), [x - 1.1, .55, 1], scene)
        mesh(new THREE.BoxGeometry(.12, 1.1, .12), mat('#4e5a60'), [x + 1.1, .55, 1], scene)
        mesh(new THREE.BoxGeometry(1.1, .7, .12), mat('#263b44'), [x, 1.65, .94], scene)
      }
    } else if (environment === 'restaurant') {
      for (const x of [-4, 0, 4]) {
        mesh(new THREE.CylinderGeometry(.12, .12, 1.4, 8), mat('#704d35'), [x, .7, 1], scene)
        mesh(new THREE.CylinderGeometry(1.3, 1.3, .14, 12), mat('#ddb96c'), [x, 1.4, 1], scene)
      }
    } else if (environment === 'science_museum') {
      for (const x of [-5, 0, 5]) {
        mesh(new THREE.DodecahedronGeometry(1.15, 0), mat(colors[2]), [x, 1.2, -1], scene)
        mesh(new THREE.TorusGeometry(.7, .09, 6, 16), mat('#baf7ff'), [x, 2.5, -1], scene).rotation.x = Math.PI / 2
      }
    } else if (environment === 'park') {
      for (const x of [-5, -1, 4]) {
        mesh(new THREE.CylinderGeometry(.25, .38, 2.2, 8), mat('#704d35'), [x, 1.1, -2], scene)
        mesh(new THREE.DodecahedronGeometry(1.35, 1), mat('#4f9a54'), [x, 2.8, -2], scene)
      }
    } else if (environment === 'city_street') {
      for (const x of [-5, 5]) {
        mesh(new THREE.BoxGeometry(.12, 4.8, .12), mat('#3d4a52'), [x, 2.4, -4], scene)
        mesh(new THREE.BoxGeometry(1.4, .18, .18), mat('#3d4a52'), [x, 4.6, -4], scene)
        mesh(new THREE.BoxGeometry(.7, .9, .7), mat('#e7d58a'), [x, 4.1, -4], scene)
      }
    }
  }
  const key = scene.children.find((item) => item instanceof THREE.DirectionalLight)
  if (key) key.position.set(environment.includes('evening') ? -8 : -5, 12, 8)
}

interface Rig {
  root: THREE.Group
  head: THREE.Group
  mouth: THREE.Mesh
  leftArm: THREE.Group
  rightArm: THREE.Group
  leftForearm: THREE.Group
  rightForearm: THREE.Group
  leftLeg: THREE.Group
  rightLeg: THREE.Group
  leftFoot: THREE.Mesh
  rightFoot: THREE.Mesh
  leftHand: THREE.Mesh
  rightHand: THREE.Mesh
  eyebrows: THREE.Mesh[]
}

function makeCharacter(primary: string, pants: string, hair: string, skin: string, x: number, z: number, scale = 1, species = 'human'): Rig {
  const root = new THREE.Group()
  root.position.set(x, 0, z)
  root.scale.setScalar(scale)
  scene.add(root)
  const pelvis = new THREE.Group()
  root.add(pelvis)
  mesh(new THREE.BoxGeometry(.86, .75, .48), mat(primary), [0, 1.55, 0], pelvis)
  mesh(new THREE.CylinderGeometry(.34, .42, .42, 6), mat(pants), [0, 1.05, 0], pelvis)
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
  const leftFoot = mesh(new THREE.BoxGeometry(.35, .22, .62), mat('#242d32'), [0, -1.02, .12], leftLeg)
  const rightLeg = new THREE.Group(); rightLeg.position.set(.28, 1.05, 0); root.add(rightLeg)
  mesh(new THREE.CapsuleGeometry(.16, .62, 3, 6), mat(pants), [0, -.42, 0], rightLeg)
  const rightFoot = mesh(new THREE.BoxGeometry(.35, .22, .62), mat('#242d32'), [0, -1.02, .12], rightLeg)

  mesh(new THREE.SphereGeometry(.055, 8, 6), mat('#162126'), [-.16, .12, .43], head)
  mesh(new THREE.SphereGeometry(.055, 8, 6), mat('#162126'), [.16, .12, .43], head)
  mesh(new THREE.ConeGeometry(.07, .13, 5), mat(skin), [0, -.02, .48], head).rotation.x = Math.PI
  mesh(new THREE.BoxGeometry(.28, .018, .04), mat('#62343a'), [0, -.16, .50], head)
  if (species === 'dog') {
    mesh(new THREE.ConeGeometry(.18, .55, 5), mat(hair), [-.42, .42, -.02], head).rotation.z = -.35
    mesh(new THREE.ConeGeometry(.18, .55, 5), mat(hair), [.42, .42, -.02], head).rotation.z = .35
    mesh(new THREE.CapsuleGeometry(.10, .70, 3, 6), mat(hair), [.72, .55, -.10], root).rotation.z = -.75
  } else if (species === 'bus_driver') {
    mesh(new THREE.CylinderGeometry(.48, .48, .12, 12), mat('#263e58'), [0, .42, 0], head)
    mesh(new THREE.BoxGeometry(.90, .12, .12), mat('#263e58'), [0, .48, .40], head)
  }
  const leftEyebrow = mesh(new THREE.BoxGeometry(.25, .045, .04), mat(hair), [-.16, .30, .45], head)
  const rightEyebrow = mesh(new THREE.BoxGeometry(.25, .045, .04), mat(hair), [.16, .30, .45], head)
  const mouth = mesh(new THREE.BoxGeometry(.25, .055, .035), mat('#7a3038'), [0, -.17, .46], head)
  return { root, head, mouth, leftArm, rightArm, leftForearm, rightForearm, leftLeg, rightLeg, leftFoot, rightFoot, leftHand, rightHand, eyebrows: [leftEyebrow, rightEyebrow] }
}

let rigs = new Map<string, Rig>()
let activeSceneIndex = 0
let frameTime = 0

function clearEnvironment() {
  for (let i = scene.children.length - 1; i >= 0; i--) {
    const child = scene.children[i]
    if (child !== sun && !(child instanceof THREE.HemisphereLight)) scene.remove(child)
  }
  rigs.clear()
}

function buildScene(sceneIndex: number) {
  const next = plan.scenes?.[sceneIndex]
  if (!next) return
  clearEnvironment()
  makeEnvironment(next.environment)
  const definitions = plan.characters || []
  next.characters.forEach((direction, index) => {
    const definition = definitions.find(item => item.character_id === direction.character_id)
    const clothing = definition?.appearance?.clothing
    const primary = clothing === 'teal' ? '#63c6ca' : clothing === 'violet' ? '#8971d8' : clothing === 'green' ? '#62a66f' : clothing === 'gold' ? '#e4b84b' : '#ff7a68'
    const pants = index % 2 ? '#45596b' : '#263e58'
    const hair = ['#2a2522', '#603d29', '#4a382f'][index % 3]
    const position = direction.position || [index - 1, 0, 2]
    const species = definition?.appearance?.species || 'human'
    const rig = makeCharacter(primary, pants, hair, '#c99066', position[0] || 0, position[2] || 2, 1, species)
    rigs.set(direction.character_id, rig)
  })
  const storyText = `${next.narration || ''} ${next.visual_metaphor || ''}`.toLowerCase()
  if (storyText.includes('envelope') || storyText.includes('package') || storyText.includes('delivery')) {
    const parcel = mesh(new THREE.BoxGeometry(.55, .38, .38), mat('#d9b66a'), [1.8, 1.25, 2.4], scene)
    parcel.rotation.z = .12
  }
  if (storyText.includes('umbrella') || storyText.includes('rain')) {
    const umbrella = mesh(new THREE.CylinderGeometry(.12, .12, 2.1, 8), mat('#3e4a58'), [-2.0, 1.15, 2.4], scene)
    umbrella.rotation.z = .18
    const canopy = mesh(new THREE.CylinderGeometry(1.05, .22, .38, 12), mat('#77aaca'), [-2.0, 2.18, 2.4], scene)
    canopy.rotation.z = .18
  }
  if (storyText.includes('key') || storyText.includes('ticket')) {
    mesh(new THREE.TorusGeometry(.18, .055, 6, 10), mat('#e7c85d'), [1.8, 1.25, 2.5], scene).rotation.x = Math.PI / 2
    mesh(new THREE.BoxGeometry(.08, .48, .08), mat('#e7c85d'), [2.2, 1.05, 2.5], scene)
  }
  if (storyText.includes('telescope') || storyText.includes('observatory') || storyText.includes('astronom')) {
    mesh(new THREE.CylinderGeometry(.28, .28, 3.2, 10), mat('#3e4a58'), [2.2, 1.6, 1.6], scene).rotation.z = .65
    mesh(new THREE.CylinderGeometry(.55, .55, .65, 12), mat('#9fc0c9'), [3.15, 2.75, 1.6], scene).rotation.z = .65
  }
  if (storyText.includes('door') || storyText.includes('enter') || next.environment.includes('hallway')) {
    mesh(new THREE.BoxGeometry(1.65, 3.2, .16), mat('#70483a'), [3.8, 1.6, -3], scene)
  }
  activeSceneIndex = sceneIndex
}

function sceneAt(time: number) {
  let cursor = 0
  const scenes = plan.scenes || []
  for (let i = 0; i < scenes.length; i++) {
    const end = cursor + Number(scenes[i].duration)
    if (time < end) return { index: i, scene: scenes[i], local: time - cursor, cursor }
    cursor = end
  }
  return { index: Math.max(0, scenes.length - 1), scene: scenes[Math.max(0, scenes.length - 1)], local: 0, cursor }
}

function resetRig(rig: Rig) {
  rig.leftArm.rotation.set(0, 0, .12)
  rig.rightArm.rotation.set(0, 0, -.12)
  rig.leftForearm.rotation.set(0, 0, 0)
  rig.rightForearm.rotation.set(0, 0, 0)
  rig.leftLeg.rotation.set(0, 0, 0)
  rig.rightLeg.rotation.set(0, 0, 0)
  rig.head.rotation.set(0, 0, 0)
  rig.mouth.scale.set(1, 1, 1)
  rig.eyebrows.forEach(item => item.rotation.z = 0)
}

function walk(rig: Rig, time: number, speed = 1) {
  const swing = Math.sin(time * 7 * speed) * .48
  rig.leftLeg.rotation.x = swing
  rig.rightLeg.rotation.x = -swing
  rig.leftArm.rotation.x = -swing * .65
  rig.rightArm.rotation.x = swing * .65
  rig.root.position.y = Math.abs(Math.sin(time * 7 * speed)) * .05
}

function setCaption(text: string) {
  const clean = text.replace(/\s+/g, ' ').trim()
  if (captionElement.textContent !== clean) captionElement.textContent = clean
}

function update(time: number) {
  frameTime = time
  const current = sceneAt(time)
  if (current.index !== activeSceneIndex) buildScene(current.index)
  const currentScene = current.scene
  rigs.forEach(rig => resetRig(rig))
  rigs.forEach((rig, characterId) => {
    const direction = currentScene.characters.find(item => item.character_id === characterId)
    if (!direction) return
    const progress = Math.min(1, current.local / Math.max(.1, currentScene.duration))
    const baseX = direction.position?.[0] || 0
    if (direction.action.includes('walk')) {
      walk(rig, time, 1)
      rig.root.position.x = baseX + Math.sin(progress * Math.PI) * .7
    }
    if (direction.action.includes('running')) {
      walk(rig, time, 2.4)
      rig.root.position.x = baseX - .9 + progress * 2.0
      rig.root.rotation.z = -.08 + Math.sin(time * 10) * .04
    }
    if (direction.action.includes('wave')) {
      rig.rightArm.rotation.z = -2.1
      rig.rightArm.rotation.x = Math.sin(time * 5) * .25
    }
    if (direction.action.includes('laugh')) {
      rig.head.rotation.z = Math.sin(time * 8) * .05
      rig.mouth.scale.y = 2.8
    }
    if (direction.action.includes('listening')) {
      rig.head.rotation.y = Math.sin(time * 1.8) * .18
      rig.eyebrows.forEach((item, index) => item.rotation.z = index === 0 ? -.08 : .08)
    }
    if (direction.action.includes('look') || direction.action.includes('looking')) {
      rig.head.rotation.y = Math.sin(time * 1.4) * .28
    }
    if (direction.action.includes('sit') || direction.action.includes('fall')) {
      rig.root.position.y = -.38
      rig.leftLeg.rotation.x = -1.25
      rig.rightLeg.rotation.x = -1.25
    }
    if (direction.action.includes('point')) rig.rightArm.rotation.z = -2.35
    if (direction.action.includes('grabb') || direction.action.includes('pick')) {
      rig.rightArm.rotation.z = -1.55
      rig.rightForearm.rotation.x = -.65
      rig.rightHand.position.y = -.42
    }
    if (direction.action.includes('drop')) {
      rig.rightArm.rotation.z = -1.05
      rig.rightForearm.rotation.x = -.15
    }
    if (direction.action.includes('turn')) {
      rig.root.rotation.y = -.8 + Math.sin(time * 2) * .18
      rig.head.rotation.y = Math.sin(time * 3) * .28
    }
    if (direction.action.includes('surprised')) {
      rig.eyebrows.forEach((item, index) => item.rotation.z = index === 0 ? -.16 : .16)
      rig.head.rotation.x = -.08
    }
    if (direction.action.includes('talk') || direction.dialogue) rig.mouth.scale.y = .5 + Math.abs(Math.sin(time * 20)) * 2.2
  })
  setCaption(currentScene.narration || currentScene.caption || '')

  const shot = currentScene.camera?.shot || 'medium'
  const progress = Math.min(1, current.local / Math.max(.1, currentScene.duration))
  let pos = new THREE.Vector3()
  let look = new THREE.Vector3(0, 1.35, 2)
  if (shot === 'wide') pos.set(-4.8 + progress * 1.2, 3.4, 10)
  else if (shot === 'close_up') pos.set(0, 2.7, 4.8)
  else if (shot === 'low_angle') pos.set(3.8, .7, 7.2)
  else if (shot === 'high_angle') pos.set(-1.2, 7.2, 7)
  else if (shot === 'over_the_shoulder') pos.set(3.7, 3.1, 5.2)
  else pos.set(3.2 - progress * 1.1, 3.1, 7)
  if (currentScene.camera?.movement === 'tracking') look.x = progress * 1.4 - .7
  camera.position.lerp(pos, .12)
  camera.lookAt(look)
  renderer.render(scene, camera)
}

declare global { interface Window { setRenderTime: (time: number) => void; loadRenderPlan: (nextPlan: RenderPlan) => void } }
window.loadRenderPlan = (nextPlan: RenderPlan) => {
  plan = nextPlan
  rigs.clear()
  activeSceneIndex = -1
  buildScene(0)
  update(frameTime)
}
window.setRenderTime = update
buildScene(0)
update(0)
