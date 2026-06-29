<template>
  <div class="page">
    <!-- 首页 -->
    <div v-if="page === 'home'" class="card home-card">
      <h1>口算练习系统</h1>
      <p class="desc">请选择学生信息和练习模式</p>

      <div class="form-row">
        <label>姓名</label>
        <input v-model="username" class="small-input" placeholder="请输入姓名" />
      </div>

      <div class="form-row">
        <label>年级</label>
        <select v-model.number="grade">
          <option :value="1">一年级</option>
          <option :value="2">二年级</option>
          <option :value="3">三年级及以上</option>
        </select>
      </div>

      <div class="form-row">
        <label>题型</label>
        <select v-model="questionType">
          <option
            v-for="item in questionTypeOptions"
            :key="item.value"
            :value="item.value"
          >
            {{ item.label }}
          </option>
        </select>
      </div>

      <div class="home-buttons">
        <button @click="startPractice">练习模式</button>
        <button class="test" @click="startTest">测试模式</button>
      </div>

      <div class="tips-box">
        <h3>当前题型说明</h3>
        <p>{{ currentTypeDescription }}</p>
      </div>

      <!-- 历史记录 -->
      <div class="record-box">
        <div class="record-title">
          <h2>历史记录</h2>
          <div>
            <button class="small-btn" @click="loadHistory">刷新</button>
            <button class="small-btn clear" @click="clearHistory">清空</button>
          </div>
        </div>

        <table v-if="historyList.length > 0">
          <thead>
            <tr>
              <th>姓名</th>
              <th>模式</th>
              <th>年级</th>
              <th>题型</th>
              <th>正确数</th>
              <th>正确率</th>
              <th>用时</th>
              <th>时间</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="item in historyList" :key="item.id">
              <td>{{ item.username }}</td>
              <td>{{ formatMode(item.mode) }}</td>
              <td>{{ item.grade }}</td>
              <td>{{ formatQuestionType(item.question_type) }}</td>
              <td>{{ item.correct_count }} / {{ item.total_count }}</td>
              <td>{{ item.accuracy }}%</td>
              <td>{{ formatTime(item.duration) }}</td>
              <td>{{ item.created_at }}</td>
            </tr>
          </tbody>
        </table>

        <p v-else class="empty">暂无历史记录</p>
      </div>

      <!-- 错题记录 -->
      <div class="record-box">
        <div class="record-title">
          <h2>错题记录</h2>
          <div>
            <button class="small-btn" @click="loadWrongQuestions">刷新</button>
            <button class="small-btn clear" @click="clearWrongQuestions">清空</button>
          </div>
        </div>

        <table v-if="wrongList.length > 0">
          <thead>
            <tr>
              <th>姓名</th>
              <th>年级</th>
              <th>题型</th>
              <th>题目</th>
              <th>你的答案</th>
              <th>正确答案</th>
              <th>时间</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="item in wrongList" :key="item.id">
              <td>{{ item.username }}</td>
              <td>{{ item.grade }}</td>
              <td>{{ formatQuestionType(item.question_type) }}</td>
              <td>{{ item.question }}</td>
              <td class="wrong">{{ item.user_answer }}</td>
              <td class="right">{{ item.correct_answer }}</td>
              <td>{{ item.created_at }}</td>
            </tr>
          </tbody>
        </table>

        <p v-else class="empty">暂无错题记录</p>
      </div>
    </div>

    <!-- 答题页面 -->
    <div v-else class="card work-card">
      <h1>{{ modeTitle }}</h1>

      <div class="top-info">
        <span>姓名：{{ username || '未命名学生' }}</span>
        <span>用时：{{ formatTime(currentTime) }}</span>
        <span>正确率：{{ currentAccuracy }}%</span>
      </div>

      <div class="progress">
        <span v-if="mode === 'test'">
          第 {{ currentIndex + 1 }} / {{ questions.length }} 题
        </span>
        <span v-else>
          已答 {{ answers.length }} 题
        </span>
      </div>

      <div class="question-type-tag">
        {{ formatQuestionType(questionType) }}
      </div>

      <div v-if="currentQuestion" class="question">
        {{ currentQuestion.question }} = ?
      </div>

      <input
        v-model="answer"
        type="number"
        placeholder="请输入答案"
        @keyup.enter="submitAnswer"
      />

      <div class="btn-group">
        <button :disabled="locked" @click="submitAnswer">提交答案</button>
        <button class="gray" @click="endAndBackHome">结束并返回</button>
      </div>

      <div v-if="result" class="feedback" :class="feedbackClass">
        <p class="feedback-main">{{ result }}</p>
        <p class="feedback-sub">{{ feedbackText }}</p>
      </div>
    </div>

    <!-- 测试结果弹窗 -->
    <div v-if="showResultModal" class="mask">
      <div class="modal">
        <h2>测试完成</h2>

        <p>总题数：{{ finalResult.total_count }}</p>
        <p>正确数：{{ finalResult.correct_count }}</p>
        <p>错误数：{{ finalResult.wrong_count }}</p>
        <p>正确率：{{ finalResult.accuracy }}%</p>
        <p>用时：{{ formatTime(finalResult.duration) }}</p>

        <div class="final-comment">
          {{ finalComment }}
        </div>

        <div class="btn-group">
          <button @click="startTest">再测一次</button>
          <button class="gray" @click="finishTest">返回首页</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'

const API_BASE = 'http://127.0.0.1:5000'

const page = ref('home')
const mode = ref('practice')

const username = ref('未命名学生')
const grade = ref(1)
const questionType = ref('add_sub_20')

const questions = ref([])
const currentIndex = ref(0)
const answer = ref('')
const answers = ref([])
const result = ref('')
const feedbackText = ref('')
const feedbackClass = ref('')
const locked = ref(false)

const startTime = ref(0)
const currentTime = ref(0)
const timer = ref(null)

const historyList = ref([])
const wrongList = ref([])

const showResultModal = ref(false)
const finalResult = ref({
  total_count: 0,
  correct_count: 0,
  wrong_count: 0,
  accuracy: 0,
  duration: 0
})

const sessionSaved = ref(false)

const correctFeedbacks = [
  '不错嘛，这手速有点像开了小挂。',
  '可以可以，数学小马达启动成功。',
  '这题被你拿下了，下一题别飘。',
  '答对了！看来脑袋今天在线。',
  '稳得一批，继续保持。'
]

const wrongFeedbacks = [
  '哎呀，这题都翻车了，赶紧扶一下。',
  '小脑袋瓜刚才是不是短路了一秒？',
  '答案跑偏了，数学老师看了会沉默三秒。',
  '差一点点，别急，再算一遍它就老实了。',
  '这题在偷偷笑你，下一题把面子找回来。',
  '计算器看了都想递你一张草稿纸。',
  '没事，错题就是来送经验值的。',
  '这波属于手比脑子快，重新稳一下。'
]

const questionTypeOptions = computed(() => {
  if (grade.value === 1) {
    return [
      { value: 'add_10', label: '10以内加法' },
      { value: 'sub_10', label: '10以内减法' },
      { value: 'add_sub_20', label: '20以内加减法' },
      { value: 'add_sub_100', label: '100以内简单加减法' }
    ]
  }

  if (grade.value === 2) {
    return [
      { value: 'add_sub_100', label: '100以内加减法' },
      { value: 'mul_table', label: '表内乘法' },
      { value: 'div_table', label: '表内除法' },
      { value: 'add_sub_mix', label: '加减混合' },
      { value: 'mul_div_mix', label: '乘除混合' },
      { value: 'mixed_easy', label: '简单四则混合' },
      { value: 'paren_easy', label: '简单小括号运算' }
    ]
  }

  return [
    { value: 'add_sub_100', label: '100以内加减法' },
    { value: 'mul_table', label: '表内乘法' },
    { value: 'div_table', label: '表内除法' },
    { value: 'add_sub_mix', label: '加减混合' },
    { value: 'mul_div_mix', label: '乘除混合' },
    { value: 'mixed_easy', label: '四则混合' },
    { value: 'paren_easy', label: '带小括号运算' }
  ]
})

const typeDescriptions = {
  add_10: '适合刚开始练习加法的学生，结果控制在10以内。',
  sub_10: '适合练习基础减法，结果不会出现负数。',
  add_sub_20: '适合一年级常见的20以内加减法。',
  add_sub_100: '适合100以内加减法练习。',
  mul_table: '适合九九乘法表范围内的乘法练习。',
  div_table: '适合表内除法，题目会保证可以整除。',
  add_sub_mix: '加减两步混合计算，例如 36 + 12 - 8。',
  mul_div_mix: '乘除两步混合计算，例如 6 × 8 ÷ 4。',
  mixed_easy: '简单四则混合，重点练习先乘除后加减。',
  paren_easy: '带小括号运算，重点练习先算括号里面。'
}

const currentTypeDescription = computed(() => {
  return typeDescriptions[questionType.value] || '请选择题型。'
})

const currentQuestion = computed(() => {
  return questions.value[currentIndex.value] || null
})

const modeTitle = computed(() => {
  return mode.value === 'practice' ? '练习模式' : '测试模式'
})

const correctCountNow = computed(() => {
  return answers.value.filter(item => item.is_correct).length
})

const currentAccuracy = computed(() => {
  if (answers.value.length === 0) return 0
  return Math.round((correctCountNow.value / answers.value.length) * 100)
})

const finalComment = computed(() => {
  const accuracy = Number(finalResult.value.accuracy) || 0

  if (accuracy === 100) {
    return '满分！这波属于数学小霸王上线。'
  }

  if (accuracy >= 80) {
    return '挺强的，错的几题再看看，别让它们嚣张。'
  }

  if (accuracy >= 60) {
    return '及格了，但别骄傲，错题还在后面盯着你。'
  }

  return '这次有点惨烈，不过没关系，错题本就是复活甲。'
})

watch(grade, () => {
  const exists = questionTypeOptions.value.some(item => item.value === questionType.value)

  if (!exists) {
    questionType.value = questionTypeOptions.value[0].value
  }
})

async function startPractice() {
  mode.value = 'practice'
  page.value = 'work'
  showResultModal.value = false
  resetSession()
  startTimer()
  await generatePracticeQuestion()
}

async function startTest() {
  mode.value = 'test'
  page.value = 'work'
  showResultModal.value = false
  resetSession()
  startTimer()

  await generateQuestions(10)
}

function resetSession() {
  questions.value = []
  currentIndex.value = 0
  answer.value = ''
  answers.value = []
  result.value = ''
  feedbackText.value = ''
  feedbackClass.value = ''
  locked.value = false
  currentTime.value = 0
  sessionSaved.value = false

  finalResult.value = {
    total_count: 0,
    correct_count: 0,
    wrong_count: 0,
    accuracy: 0,
    duration: 0
  }
}

async function generateQuestions(count) {
  try {
    const res = await fetch(`${API_BASE}/api/generate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        grade: grade.value,
        question_type: questionType.value,
        count
      })
    })

    const data = await res.json()

    if (data.code === 200) {
      questions.value = data.questions
      currentIndex.value = 0
      answer.value = ''
    } else {
      alert('题目生成失败')
    }
  } catch (error) {
    console.error(error)
    alert('无法连接后端，请确认 Flask 是否已经启动')
  }
}

async function generatePracticeQuestion() {
  await generateQuestions(1)
}

async function submitAnswer() {
  if (locked.value) return

  if (!currentQuestion.value) {
    alert('当前没有题目')
    return
  }

  if (answer.value === '') {
    result.value = '请先输入答案'
    feedbackText.value = '空着不写，这题可不会自己投降。'
    feedbackClass.value = 'bad'
    return
  }

  locked.value = true

  const q = currentQuestion.value
  const userAnswer = answer.value
  const correctAnswer = q.answer

  const isCorrect = Number(userAnswer) === Number(correctAnswer)

  answers.value.push({
    question: q.question,
    user_answer: userAnswer,
    correct_answer: correctAnswer,
    is_correct: isCorrect
  })

  if (isCorrect) {
    result.value = '回答正确！'
    feedbackText.value = randomText(correctFeedbacks)
    feedbackClass.value = 'good'
  } else {
    result.value = `回答错误，正确答案是 ${correctAnswer}`
    feedbackText.value = randomText(wrongFeedbacks)
    feedbackClass.value = 'bad'
  }

  if (mode.value === 'practice') {
    setTimeout(async () => {
      result.value = ''
      feedbackText.value = ''
      feedbackClass.value = ''
      answer.value = ''
      await generatePracticeQuestion()
      locked.value = false
    }, 1000)
  } else {
    if (currentIndex.value >= questions.value.length - 1) {
      stopTimer()
      await saveSession()
      showResultModal.value = true
      locked.value = false
    } else {
      setTimeout(() => {
        currentIndex.value++
        answer.value = ''
        result.value = ''
        feedbackText.value = ''
        feedbackClass.value = ''
        locked.value = false
      }, 1000)
    }
  }
}

async function saveSession() {
  if (sessionSaved.value) return

  if (answers.value.length === 0) {
    return
  }

  try {
    const res = await fetch(`${API_BASE}/api/submit`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        username: username.value || '未命名学生',
        mode: mode.value,
        grade: grade.value,
        question_type: questionType.value,
        duration: currentTime.value,
        answers: answers.value
      })
    })

    const data = await res.json()

    if (data.code === 200) {
      finalResult.value = data
      sessionSaved.value = true
      await loadHistory()
      await loadWrongQuestions()
    } else {
      alert('记录保存失败')
    }
  } catch (error) {
    console.error(error)
    alert('记录保存失败，请确认后端是否启动')
  }
}

async function endAndBackHome() {
  stopTimer()

  if (answers.value.length > 0 && !sessionSaved.value) {
    await saveSession()
  }

  page.value = 'home'
  showResultModal.value = false
  await loadHistory()
  await loadWrongQuestions()
}

async function finishTest() {
  showResultModal.value = false
  page.value = 'home'
  await loadHistory()
  await loadWrongQuestions()
}

function startTimer() {
  stopTimer()
  startTime.value = Date.now()

  timer.value = setInterval(() => {
    currentTime.value = Math.floor((Date.now() - startTime.value) / 1000)
  }, 1000)
}

function stopTimer() {
  if (timer.value) {
    clearInterval(timer.value)
    timer.value = null
  }

  if (startTime.value) {
    currentTime.value = Math.floor((Date.now() - startTime.value) / 1000)
  }
}

async function loadHistory() {
  try {
    const res = await fetch(`${API_BASE}/api/history`)
    const data = await res.json()

    if (data.code === 200) {
      historyList.value = data.records
    }
  } catch (error) {
    console.error(error)
  }
}

async function loadWrongQuestions() {
  try {
    const res = await fetch(`${API_BASE}/api/wrong`)
    const data = await res.json()

    if (data.code === 200) {
      wrongList.value = data.wrong_questions
    }
  } catch (error) {
    console.error(error)
  }
}

async function clearHistory() {
  const ok = confirm('确定要清空历史记录吗？')
  if (!ok) return

  try {
    const res = await fetch(`${API_BASE}/api/history`, {
      method: 'DELETE'
    })

    const data = await res.json()

    if (data.code === 200) {
      await loadHistory()
    }
  } catch (error) {
    console.error(error)
    alert('清空失败，请确认后端是否启动')
  }
}

async function clearWrongQuestions() {
  const ok = confirm('确定要清空错题记录吗？')
  if (!ok) return

  try {
    const res = await fetch(`${API_BASE}/api/wrong`, {
      method: 'DELETE'
    })

    const data = await res.json()

    if (data.code === 200) {
      await loadWrongQuestions()
    }
  } catch (error) {
    console.error(error)
    alert('清空失败，请确认后端是否启动')
  }
}

function randomText(list) {
  const index = Math.floor(Math.random() * list.length)
  return list[index]
}

function formatTime(seconds) {
  seconds = Number(seconds) || 0
  const min = Math.floor(seconds / 60)
  const sec = seconds % 60
  return `${min}分${sec}秒`
}

function formatMode(value) {
  if (value === 'test') return '测试'
  return '练习'
}

function formatQuestionType(value) {
  const map = {
    '+': '加法',
    '-': '减法',
    '*': '乘法',
    '/': '除法',
    add_10: '10以内加法',
    sub_10: '10以内减法',
    add_sub_20: '20以内加减法',
    add_sub_100: '100以内加减法',
    mul_table: '表内乘法',
    div_table: '表内除法',
    add_sub_mix: '加减混合',
    mul_div_mix: '乘除混合',
    mixed_easy: '四则混合',
    paren_easy: '小括号运算',
    mixed: '混合'
  }

  return map[value] || value
}

onMounted(async () => {
  await loadHistory()
  await loadWrongQuestions()
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  background-image:
    linear-gradient(rgba(0, 0, 0, 0.35), rgba(0, 0, 0, 0.55)),
    url('/bg.png');
  background-size: cover;
  background-position: center;
  background-attachment: fixed;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding: 40px 20px;
  font-family: Arial, sans-serif;
}

.card {
  background: rgba(255, 255, 255, 0.32);
  backdrop-filter: blur(6px);
  -webkit-backdrop-filter: blur(6px);
  border: 1px solid rgba(255, 255, 255, 0.28);
  border-radius: 22px;
  text-align: center;
  box-shadow: 0 18px 45px rgba(0, 0, 0, 0.5);
}

.home-card {
  width: 980px;
  padding: 36px;
}

.work-card {
  width: 660px;
  padding: 40px;
  margin-top: 80px;
}

h1 {
  font-size: 44px;
  margin-bottom: 12px;
  color: #ff4057;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.35);
}

h2 {
  color: #111;
}

.desc {
  color: #333;
  margin-bottom: 24px;
}

.form-row {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px;
  margin: 12px 0;
}

.form-row label {
  width: 60px;
  text-align: right;
  color: #111;
  font-weight: bold;
}

.small-input,
select {
  width: 240px;
  padding: 10px 12px;
  border: 1px solid rgba(255, 255, 255, 0.55);
  border-radius: 10px;
  font-size: 16px;
  background: rgba(255, 255, 255, 0.7);
  color: #111;
  outline: none;
}

.small-input:focus,
select:focus {
  border-color: #409eff;
  box-shadow: 0 0 0 3px rgba(64, 158, 255, 0.18);
}

.home-buttons {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin: 26px 0 30px;
}

button {
  padding: 12px 26px;
  border: none;
  border-radius: 10px;
  background: #42b883;
  color: white;
  font-size: 18px;
  font-weight: bold;
  cursor: pointer;
  box-shadow: 0 8px 18px rgba(0, 0, 0, 0.18);
}

button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

button:hover {
  opacity: 0.9;
  transform: translateY(-1px);
}

.test {
  background: #409eff;
}

.gray {
  background: #777;
}

.clear {
  background: #e76f51;
}

.small-btn {
  padding: 8px 14px;
  font-size: 14px;
  margin-left: 8px;
}

.tips-box {
  background: rgba(255, 255, 255, 0.26);
  border: 1px solid rgba(255, 255, 255, 0.22);
  border-radius: 14px;
  padding: 16px 20px;
  margin: 10px auto 24px;
  width: 70%;
  text-align: left;
}

.tips-box h3 {
  margin: 0 0 8px;
  color: #111;
}

.tips-box p {
  margin: 0;
  color: #222;
}

.record-box {
  margin-top: 28px;
  padding-top: 22px;
  border-top: 1px solid rgba(255, 255, 255, 0.35);
}

.record-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.record-title h2 {
  margin: 0;
  color: #111;
  text-shadow: 0 1px 5px rgba(255, 255, 255, 0.35);
}

table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 18px;
  font-size: 14px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 12px;
  overflow: hidden;
}

th,
td {
  border-bottom: 1px solid rgba(255, 255, 255, 0.22);
  padding: 10px;
}

th {
  background: rgba(255, 255, 255, 0.32);
  color: #333;
  font-weight: bold;
}

td {
  background: rgba(255, 255, 255, 0.13);
  color: #333;
}

tbody tr:hover td {
  background: rgba(255, 255, 255, 0.24);
}

.empty {
  margin-top: 20px;
  color: #222;
}

.top-info {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  margin: 20px 0;
  color: #111;
  font-weight: bold;
}

.progress {
  font-size: 18px;
  color: #006dff;
  margin-bottom: 16px;
  font-weight: bold;
}

.question-type-tag {
  display: inline-block;
  padding: 6px 14px;
  border-radius: 999px;
  background: rgba(64, 158, 255, 0.18);
  color: #005bd1;
  font-size: 15px;
  font-weight: bold;
  margin-bottom: 12px;
}

.question {
  font-size: 48px;
  font-weight: bold;
  margin: 24px 0 30px;
  color: #111;
  text-shadow: 0 2px 10px rgba(255, 255, 255, 0.35);
}

.work-card input {
  width: 80%;
  padding: 12px;
  font-size: 22px;
  text-align: center;
  border: 1px solid rgba(255, 255, 255, 0.55);
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.72);
  color: #111;
  outline: none;
}

.work-card input:focus {
  border-color: #409eff;
  box-shadow: 0 0 0 3px rgba(64, 158, 255, 0.18);
}

.btn-group {
  display: flex;
  justify-content: center;
  gap: 12px;
  margin-top: 24px;
}

.feedback {
  margin-top: 24px;
  padding: 16px 20px;
  border-radius: 14px;
  backdrop-filter: blur(4px);
}

.feedback-main {
  margin: 0 0 8px;
  font-size: 22px;
  font-weight: bold;
}

.feedback-sub {
  margin: 0;
  font-size: 17px;
}

.feedback.good {
  background: rgba(236, 253, 243, 0.68);
  color: #146c43;
}

.feedback.bad {
  background: rgba(255, 241, 240, 0.72);
  color: #c0392b;
}

.wrong {
  color: #e63946;
  font-weight: bold;
}

.right {
  color: #1f9d55;
  font-weight: bold;
}

.mask {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.55);
  display: flex;
  justify-content: center;
  align-items: center;
}

.modal {
  width: 400px;
  padding: 30px;
  background: rgba(255, 255, 255, 0.78);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  border-radius: 16px;
  text-align: center;
  box-shadow: 0 18px 45px rgba(0, 0, 0, 0.45);
}

.final-comment {
  margin-top: 18px;
  padding: 14px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.45);
  color: #111;
  font-weight: bold;
}
</style>