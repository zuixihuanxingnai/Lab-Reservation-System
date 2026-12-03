//  存储token、存储用户信息、获取token、用户信息，删除token、用户信息这些作用
const TOKEN_KEY = 'token'
const USER_KEY = 'userInfo'

// AI 对话记录：按用户隔离，保存在 localStorage
// 结构：{ [userId]: { messages: [...], lastActive: <ts> } }
const AI_HISTORY_KEY = 'ai_chat_history'
const AI_HISTORY_TTL_MS = 30 * 60 * 1000 // 30 分钟

export function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token)
}

export function removeToken() {
  localStorage.removeItem(TOKEN_KEY)
}

export function getUserInfo() {
  const str = localStorage.getItem(USER_KEY)
  return str ? JSON.parse(str) : null
}

export function setUserInfo(userInfo) {
  localStorage.setItem(USER_KEY, JSON.stringify(userInfo))
}

export function removeUserInfo() {
  localStorage.removeItem(USER_KEY)
}

// ---- AI 对话历史 ----

function readAllHistory() {
  const str = localStorage.getItem(AI_HISTORY_KEY)
  return str ? JSON.parse(str) : {}
}

function writeAllHistory(map) {
  localStorage.setItem(AI_HISTORY_KEY, JSON.stringify(map))
}

/** 读当前用户的 AI 对话，超过 30 分钟未活跃则返回 null（视为过期） */
export function loadAiHistory(userId) {
  if (!userId) return null
  const all = readAllHistory()
  const entry = all[userId]
  if (!entry || !Array.isArray(entry.messages)) return null
  if (Date.now() - (entry.lastActive || 0) > AI_HISTORY_TTL_MS) return null
  return entry.messages
}

/** 写当前用户的 AI 对话（同时刷新最后活跃时间） */
export function saveAiHistory(userId, messages) {
  if (!userId) return
  const all = readAllHistory()
  all[userId] = { messages, lastActive: Date.now() }
  writeAllHistory(all)
}

/** 清除指定用户的 AI 对话（退出登录时用） */
export function clearAiHistory(userId) {
  if (!userId) return
  const all = readAllHistory()
  if (userId in all) {
    delete all[userId]
    writeAllHistory(all)
  }
}

// 登出
export function logout() {
  // 注意：退出登录时不清除 AI 对话历史，让它按 30 分钟 TTL 自然过期
  // 这样用户重新登录仍能看到上一次的对话（30 分钟内）
  removeToken()
  removeUserInfo()
}
