// 果绒 IP 情绪 → 素材文件 映射（见 assets/characters/）
// 实际素材未就位时，用 emoji 兜底，保证 UI 可运行。

export type Emotion =
  | 'love' // 比心
  | 'laugh' // 大笑张手
  | 'shy' // 笑捂嘴
  | 'surprise' // 双手捂嘴+大眼
  | 'wink' // 眨眼比耶
  | 'phone' // 眨眼拿手机
  | 'cry' // 哭
  | 'sob' // 捂嘴哭+纸巾
  | 'popcorn' // 吃爆米花
  | 'watermelon' // 吃西瓜眨眼
  | 'rice' // 吃饭
  | 'sleep' // 睡觉
  | 'bunny' // 抱小兔
  | 'focus' // 看电脑认真
  | 'peek' // 半身探头

export const EMOTION_FILES: Record<Emotion, string> = {
  love: '/assets/characters/love.png',
  laugh: '/assets/characters/laugh.png',
  shy: '/assets/characters/shy.png',
  surprise: '/assets/characters/surprise.png',
  wink: '/assets/characters/wink.png',
  phone: '/assets/characters/phone.png',
  cry: '/assets/characters/cry.png',
  sob: '/assets/characters/sob.png',
  popcorn: '/assets/characters/popcorn.png',
  watermelon: '/assets/characters/watermelon.png',
  rice: '/assets/characters/rice.png',
  sleep: '/assets/characters/sleep.png',
  bunny: '/assets/characters/bunny.png',
  focus: '/assets/characters/focus.png',
  peek: '/assets/characters/peek.png'
}

// emoji 兜底（素材缺失时显示）
export const EMOTION_EMOJI: Record<Emotion, string> = {
  love: '🥰',
  laugh: '😄',
  shy: '🤭',
  surprise: '😮',
  wink: '😉',
  phone: '📱',
  cry: '😢',
  sob: '😭',
  popcorn: '🍿',
  watermelon: '🍉',
  rice: '🍚',
  sleep: '😴',
  bunny: '🐰',
  focus: '🧐',
  peek: '👀'
}
