package com.apexrush.nativegame

import android.opengl.GLES20
import android.opengl.GLSurfaceView
import android.opengl.Matrix
import java.nio.ByteBuffer
import java.nio.ByteOrder
import javax.microedition.khronos.egl.EGLConfig
import javax.microedition.khronos.opengles.GL10
import kotlin.math.cos
import kotlin.math.sin

/**
 * Native rendering entry point. Geometry is procedural and intentionally asset-free.
 * This is a renderer foundation; vehicle simulation and production circuit meshes are
 * separate systems and are not represented as complete here.
 */
class ApexRenderer : GLSurfaceView.Renderer {
    private var program = 0
    private var positionHandle = 0
    private var colorHandle = 0
    private var mvpHandle = 0
    private val projection = FloatArray(16)
    private val view = FloatArray(16)
    private val model = FloatArray(16)
    private val vp = FloatArray(16)
    private val mvp = FloatArray(16)
    private var roadBuffer: java.nio.FloatBuffer? = null
    private var grassBuffer: java.nio.FloatBuffer? = null
    private var roadCount = 0
    private var grassCount = 0

    private val vertexShader = """
        uniform mat4 uMvp;
        attribute vec3 aPosition;
        void main() { gl_Position = uMvp * vec4(aPosition, 1.0); }
    """.trimIndent()

    private val fragmentShader = """
        precision mediump float;
        uniform vec4 uColor;
        void main() { gl_FragColor = uColor; }
    """.trimIndent()

    override fun onSurfaceCreated(gl: GL10?, config: EGLConfig?) {
        GLES20.glClearColor(0.035f, 0.055f, 0.075f, 1f)
        GLES20.glEnable(GLES20.GL_DEPTH_TEST)
        GLES20.glDisable(GLES20.GL_CULL_FACE)
        program = linkProgram(vertexShader, fragmentShader)
        positionHandle = GLES20.glGetAttribLocation(program, "aPosition")
        colorHandle = GLES20.glGetUniformLocation(program, "uColor")
        mvpHandle = GLES20.glGetUniformLocation(program, "uMvp")
        buildCircuitGeometry()
    }

    override fun onSurfaceChanged(gl: GL10?, width: Int, height: Int) {
        GLES20.glViewport(0, 0, width, height)
        val ratio = width.toFloat() / height.coerceAtLeast(1)
        Matrix.perspectiveM(projection, 0, 48f, ratio, 0.1f, 180f)
    }

    override fun onDrawFrame(gl: GL10?) {
        GLES20.glClear(GLES20.GL_COLOR_BUFFER_BIT or GLES20.GL_DEPTH_BUFFER_BIT)
        Matrix.setLookAtM(view, 0, 0f, 13f, 19f, 0f, 0f, 0f, 0f, 1f, 0f)
        Matrix.setIdentityM(model, 0)
        Matrix.multiplyMM(vp, 0, projection, 0, view, 0)
        Matrix.multiplyMM(mvp, 0, vp, 0, model, 0)
        GLES20.glUseProgram(program)
        GLES20.glUniformMatrix4fv(mvpHandle, 1, false, mvp, 0)
        draw(grassBuffer, grassCount, 0.055f, 0.16f, 0.12f, 1f)
        draw(roadBuffer, roadCount, 0.16f, 0.18f, 0.20f, 1f)
    }

    private fun buildCircuitGeometry() {
        val road = ArrayList<Float>()
        val grass = ArrayList<Float>()
        val segments = 220
        val rx = 11.5f
        val rz = 7.5f
        val halfWidth = 1.25f
        for (i in 0 until segments) {
            val a0 = (i.toFloat() / segments) * (Math.PI * 2.0)
            val a1 = ((i + 1).toFloat() / segments) * (Math.PI * 2.0)
            val p0x = rx * cos(a0).toFloat()
            val p0z = rz * sin(a0).toFloat()
            val p1x = rx * cos(a1).toFloat()
            val p1z = rz * sin(a1).toFloat()
            val t0x = -sin(a0).toFloat()
            val t0z = cos(a0).toFloat()
            val t1x = -sin(a1).toFloat()
            val t1z = cos(a1).toFloat()
            val n0x = t0z
            val n0z = -t0x
            val n1x = t1z
            val n1z = -t1x
            val l0x = p0x + n0x * halfWidth
            val l0z = p0z + n0z * halfWidth
            val r0x = p0x - n0x * halfWidth
            val r0z = p0z - n0z * halfWidth
            val l1x = p1x + n1x * halfWidth
            val l1z = p1z + n1z * halfWidth
            val r1x = p1x - n1x * halfWidth
            val r1z = p1z - n1z * halfWidth
            triangle(road, l0x, 0.02f, l0z, r0x, 0.02f, r0z, l1x, 0.02f, l1z)
            triangle(road, r0x, 0.02f, r0z, r1x, 0.02f, r1z, l1x, 0.02f, l1z)

            val outer = halfWidth + 3.8f
            val gl0x = p0x + n0x * outer
            val gl0z = p0z + n0z * outer
            val gr0x = p0x - n0x * outer
            val gr0z = p0z - n0z * outer
            val gl1x = p1x + n1x * outer
            val gl1z = p1z + n1z * outer
            val gr1x = p1x - n1x * outer
            val gr1z = p1z - n1z * outer
            triangle(grass, gl0x, -0.04f, gl0z, gr0x, -0.04f, gr0z, gl1x, -0.04f, gl1z)
            triangle(grass, gr0x, -0.04f, gr0z, gr1x, -0.04f, gr1z, gl1x, -0.04f, gl1z)
        }
        roadBuffer = buffer(road)
        grassBuffer = buffer(grass)
        roadCount = road.size / 3
        grassCount = grass.size / 3
    }

    private fun triangle(out: MutableList<Float>, ax: Float, ay: Float, az: Float,
                         bx: Float, by: Float, bz: Float, cx: Float, cy: Float, cz: Float) {
        out.add(ax); out.add(ay); out.add(az)
        out.add(bx); out.add(by); out.add(bz)
        out.add(cx); out.add(cy); out.add(cz)
    }

    private fun buffer(values: List<Float>): java.nio.FloatBuffer =
        ByteBuffer.allocateDirect(values.size * 4).order(ByteOrder.nativeOrder())
            .asFloatBuffer().apply { values.forEach { put(it) }; position(0) }

    private fun draw(data: java.nio.FloatBuffer?, count: Int, r: Float, g: Float, b: Float, a: Float) {
        if (data == null || count == 0) return
        data.position(0)
        GLES20.glUniform4f(colorHandle, r, g, b, a)
        GLES20.glEnableVertexAttribArray(positionHandle)
        GLES20.glVertexAttribPointer(positionHandle, 3, GLES20.GL_FLOAT, false, 12, data)
        GLES20.glDrawArrays(GLES20.GL_TRIANGLES, 0, count)
        GLES20.glDisableVertexAttribArray(positionHandle)
    }

    private fun linkProgram(vertex: String, fragment: String): Int {
        val vs = compile(GLES20.GL_VERTEX_SHADER, vertex)
        val fs = compile(GLES20.GL_FRAGMENT_SHADER, fragment)
        return GLES20.glCreateProgram().also {
            GLES20.glAttachShader(it, vs)
            GLES20.glAttachShader(it, fs)
            GLES20.glLinkProgram(it)
            val status = IntArray(1)
            GLES20.glGetProgramiv(it, GLES20.GL_LINK_STATUS, status, 0)
            check(status[0] == GLES20.GL_TRUE) { GLES20.glGetProgramInfoLog(it) }
            GLES20.glDeleteShader(vs)
            GLES20.glDeleteShader(fs)
        }
    }

    private fun compile(type: Int, source: String): Int =
        GLES20.glCreateShader(type).also {
            GLES20.glShaderSource(it, source)
            GLES20.glCompileShader(it)
            val status = IntArray(1)
            GLES20.glGetShaderiv(it, GLES20.GL_COMPILE_STATUS, status, 0)
            check(status[0] == GLES20.GL_TRUE) { GLES20.glGetShaderInfoLog(it) }
        }
}
