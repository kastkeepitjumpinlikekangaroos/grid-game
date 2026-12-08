package com.gridgame.client.gl

import org.lwjgl.opengl.GL11._
import org.lwjgl.opengl.GL12._
import org.lwjgl.opengl.GL13._
import org.lwjgl.opengl.GL15._
import org.lwjgl.opengl.GL20._
import org.lwjgl.opengl.GL30._

/**
 * The composite's grade (the warm-cool tint, the contrast's S-curve, a tone curve, the saturation) as a
 * table: a function of the colour going in alone, worked out on the GPU by the composite's own lines
 * (ShaderProgram.GRADE_STEPS, gradeLutFrag) at every point of a 48^3 grid over the colours that reach it,
 * and read back by the composite in one filtered fetch where it did the arithmetic at every pixel of the
 * display. Made the first time a tone curve's is wanted, 48 draws of 48x48 into its slices.
 * One table a tone curve (softClip for the bright maps, ACES for the dark: ShaderProgram's TONE). Read
 * where the composite reads nothing but the scene (Low), whose time was the arithmetic: 64^3 points
 * measured 0.25 ms quicker a frame on a 4K display, 48^3 the same, within a level of 255 of the arithmetic.
 */
final class GradeLut {
  import GradeLut._
  /** The tables, by TONE (0 softClip, 1 ACES); made the first time each is wanted. */
  private val tex = new Array[Int](2)
  private var fbo = 0
  private var quadVao = 0
  private var quadVbo = 0

  /** The table for tone curve `tone` (0 or 1), bound to texture unit `unit`. */
  def bind(tone: Int, unit: Int): Unit = {
    if (tex(tone) == 0) make(tone)
    glActiveTexture(GL_TEXTURE0 + unit)
    glBindTexture(GL_TEXTURE_3D, tex(tone))
  }

  private def make(tone: Int): Unit = {
    val id = glGenTextures()
    glBindTexture(GL_TEXTURE_3D, id)
    glTexImage3D(GL_TEXTURE_3D, 0, GL_RGBA16F, Size, Size, Size, 0, GL_RGBA, GL_FLOAT, 0L)
    glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
    glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
    glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_WRAP_R, GL_CLAMP_TO_EDGE)
    glBindTexture(GL_TEXTURE_3D, 0)
    tex(tone) = id
    if (fbo == 0) {
      fbo = glGenFramebuffers()
      quadVao = glGenVertexArrays(); quadVbo = glGenBuffers()
      glBindVertexArray(quadVao)
      glBindBuffer(GL_ARRAY_BUFFER, quadVbo)
      glBufferData(GL_ARRAY_BUFFER, Array(-1f, -1f, 1f, -1f, -1f, 1f, 1f, 1f), GL_STATIC_DRAW)
      glVertexAttribPointer(0, 2, GL_FLOAT, false, 8, 0L)
      glEnableVertexAttribArray(0)
      glBindVertexArray(0)
    }
    val program = new ShaderProgram(MakeVert, ShaderProgram.gradeLutFrag(tone))
    val drawWas = glGetInteger(GL_DRAW_FRAMEBUFFER_BINDING)
    val vp = new Array[Int](4); glGetIntegerv(GL_VIEWPORT, vp)
    val blendWas = glIsEnabled(GL_BLEND)
    glDisable(GL_BLEND)
    glBindFramebuffer(GL_FRAMEBUFFER, fbo)
    glViewport(0, 0, Size, Size)
    program.use()
    glBindVertexArray(quadVao)
    var z = 0
    while (z < Size) {
      glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, id, 0, z)
      program.setUniform1f("uBlue", Lo + z * Step)
      glDrawArrays(GL_TRIANGLE_STRIP, 0, 4)
      z += 1
    }
    glBindVertexArray(0)
    glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, 0, 0, 0)
    program.dispose()
    glBindFramebuffer(GL_DRAW_FRAMEBUFFER, drawWas)
    glViewport(vp(0), vp(1), vp(2), vp(3))
    if (blendWas) glEnable(GL_BLEND)
  }

  def dispose(): Unit = {
    var i = 0
    while (i < tex.length) { if (tex(i) != 0) glDeleteTextures(tex(i)); tex(i) = 0; i += 1 }
    if (fbo != 0) { glDeleteFramebuffers(fbo); glDeleteVertexArrays(quadVao); glDeleteBuffers(quadVbo); fbo = 0 }
  }
}

object GradeLut {
  /** Points along each axis: 48 keep the table within a level of 255 of the arithmetic at the worst (the
    * dark end of ACES), a twentieth of a level on average; 32 were two at the worst. */
  final val Size = 48
  /** The colours the grid spans, each channel: what can reach the grade, the scene (0 to 1) with the bloom
    * screened over it (still at most 1) under the light map (times 1.2 at most), and a little more. Past
    * either end a channel is read as the end's. Not below 0: only the sharpen (High) takes a colour under
    * black. The table is read at Low (PostProcessor), where there is the scene alone. */
  final val Lo = 0f
  final val Hi = 1.25f
  final val Step: Float = (Hi - Lo) / (Size - 1)
  /** How the composite turns a colour into the table's coordinates, texel centres at the grid points. */
  final val Scale: Float = (Size - 1).toFloat / (Size * (Hi - Lo))
  final val Bias: Float = 0.5f / Size - Lo * Scale

  private val MakeVert: String =
    """#version 330 core
      |layout(location = 0) in vec2 aPos;
      |void main() { gl_Position = vec4(aPos, 0.0, 1.0); }""".stripMargin
}
