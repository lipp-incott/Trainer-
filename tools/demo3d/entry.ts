/** Trainer Log's side of the 3D demonstration. upstream/ is an unmodified copy of the TalktoFit web player. */
import { ExercisePlayer } from './upstream/index'

interface Options {
  data: string
  accent: string
  /** The person tapped a muscle: 1 is the first one, 0 is none. */
  onMuscle?: (muscle: number) => void
  /** The phone took the graphics memory away. */
  onLost?: () => void
}

class Demo {
  private readonly player: ExercisePlayer
  private readonly canvas: HTMLCanvasElement
  private gone = false
  private turn = 0
  private readonly listeners = new AbortController()

  constructor(canvas: HTMLCanvasElement, options: Options) {
    this.canvas = canvas
    this.player = new ExercisePlayer(canvas, { data: options.data, accent: options.accent, onMuscle: options.onMuscle })
    this.player.pause()
    const { controls } = this.inner
    // Never upside down, and only a little below the floor.
    controls.minPolarAngle = 0.12
    controls.maxPolarAngle = Math.PI * 0.56
    canvas.addEventListener('webglcontextlost', (e) => {
      e.preventDefault()
      if (!this.gone) options.onLost?.()
    }, { signal: this.listeners.signal })
    canvas.addEventListener('keydown', (e) => this.key(e), { signal: this.listeners.signal })
  }

  /** The parts of the upstream class that have no public access. Checked by tests/demo3d160_test.py. */
  private get inner() {
    return this.player as any
  }

  async load(motion: string, sex: 'male' | 'female', shares: number[]) {
    if (this.gone) return false
    const turn = ++this.turn
    try {
      const ok = await this.player.load(motion, sex, shares)
      if (!ok || this.gone || turn !== this.turn) return false
    } catch (error) {
      // The error of a load that was closed or replaced is nobody's business any more.
      if (this.gone || turn !== this.turn) return false
      throw error
    }
    const { controls } = this.inner
    controls.autoRotate = false
    const home = controls.getDistance()
    controls.minDistance = home * 0.3
    controls.maxDistance = home * 1.6
    return true
  }

  get state() {
    const { controls, camera } = this.inner
    // Read from the camera: the controls only know their own last move, not "Reset view".
    const at = camera.position.clone().sub(controls.target)
    return {
      playing: this.player.playing, frame: this.player.frame, frames: this.player.frames, fps: this.player.fps, speed: this.player.speed,
      mistake: (this.inner.mistake?.id ?? '') as string, wrong: this.inner.wrong as boolean, weights: { ...this.inner.weights } as Record<string, number>,
      muscle: this.inner.muscle as number, angle: Math.atan2(at.x, at.z) as number, tilt: Math.acos(at.y / at.length()) as number, distance: at.length() as number,
      memory: { ...this.inner.renderer.info.memory } as { geometries: number; textures: number },
    }
  }

  play() { if (!this.gone) this.player.play() }
  pause() { if (!this.gone) this.player.pause() }
  speed(value: number) { this.player.speed = value }
  muscle(index: number) { if (!this.gone) this.player.select(index) }
  /** Show a common mistake (wrong), or the correct form with the same place marked. null shows the whole correct movement with its muscles. */
  form(mistake: { id: string; region: string } | null, wrong: boolean) { if (!this.gone) this.player.compare(mistake, wrong) }
  /** The mistakes this motion file can really play and mark. */
  get forms(): string[] {
    const skin = this.inner.loaded?.skin
    return skin ? skin.modes.filter((id: string) => skin.clip.header.guides?.[id]) : []
  }
  reset() {
    if (this.gone) return
    const { home, loaded, mistake } = this.inner
    if (!home) return
    const guide = mistake && loaded?.skin.clip.header.guides?.[mistake.id]
    this.inner.go(guide ? this.inner.view(guide) : home)
    this.inner.wake()
  }

  /** Turn sideways and up, in radians, and zoom: 0.8 is closer. */
  nudge(turn: number, tilt: number, zoom = 1) {
    if (this.gone) return
    const { controls, camera } = this.inner
    const offset = camera.position.clone().sub(controls.target)
    const r = Math.min(controls.maxDistance, Math.max(controls.minDistance, offset.length() * zoom))
    const a = Math.atan2(offset.x, offset.z) + turn
    const p = Math.min(controls.maxPolarAngle, Math.max(controls.minPolarAngle, Math.acos(offset.y / offset.length()) + tilt))
    offset.set(r * Math.sin(p) * Math.sin(a), r * Math.cos(p), r * Math.sin(p) * Math.cos(a))
    this.inner.move = null
    camera.position.copy(controls.target).add(offset)
    camera.lookAt(controls.target)
    controls.update()
    this.inner.wake()
  }

  dispose() {
    if (this.gone) return
    this.gone = true
    this.listeners.abort()
    const inner = this.inner
    const { renderer, loaded, skins, library, scene } = inner
    // Late events (a finished download, a resize) must not start the drawing loop again.
    inner.wake = () => {}
    try {
      // The upstream player gives the skin picture back only later, and a skin that never arrived would be an unhandled error.
      loaded?.group.traverse((o: any) => { for (const material of [o.material ?? []].flat()) material.map?.dispose() })
      for (const skin of skins.values()) skin.then((texture: any) => texture.dispose(), () => {})
      skins.clear()
      this.player.dispose()
      library.shared.clear()
      scene.clear()
    } finally {
      cancelAnimationFrame(inner.raf)
      renderer.forceContextLoss()
      // Safari keeps the picture memory of a canvas until its size is taken away.
      this.canvas.width = this.canvas.height = 1
    }
  }

  private key(e: KeyboardEvent) {
    const step: Record<string, [number, number, number]> = {
      ArrowLeft: [-0.2, 0, 1], ArrowRight: [0.2, 0, 1], ArrowUp: [0, -0.12, 1], ArrowDown: [0, 0.12, 1],
      '+': [0, 0, 0.85], '=': [0, 0, 0.85], '-': [0, 0, 1.18],
    }
    if (!step[e.key]) return
    e.preventDefault()
    this.nudge(...step[e.key])
  }
}

;(window as any).TLDemo3D = Demo
