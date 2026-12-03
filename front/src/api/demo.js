// 演示模式（VUE_APP_DEMO=1）：不连后端，所有接口在浏览器里用假数据实现。
// 用途：把前端单独部署到 GitHub Pages，让 HR / 面试官点开就能看，不用装 Python 和 MySQL。
// 真实模式（默认）完全不受影响，仍然请求 Flask 的 /api/*。

const BASE = process.env.BASE_URL || '/'

const IMG = (name) => `${BASE}img/products/${name}`

const PRODUCTS = [
  { id: 1, name: '横线笔记本套装（3 本）', category: '学习用品', price: 29.9, stock: 120, image: IMG('p01.jpg'), description: 'A5 尺寸，加厚纸张，适合课堂笔记' },
  { id: 2, name: '双层玻璃杯 350ml', category: '日用品', price: 59, stock: 60, image: IMG('p02.jpg'), description: '耐热玻璃，带茶隔，办公与居家都好用' },
  { id: 3, name: '纯棉连帽卫衣', category: '衣服', price: 169, stock: 40, image: IMG('p03.jpg'), description: '320g 加厚棉，落肩版型，秋冬基础款' },
  { id: 4, name: '每日坚果礼盒（30 包）', category: '食品', price: 89.9, stock: 80, image: IMG('p04.jpg'), description: '独立小包装，混合坚果与果干' },
  { id: 5, name: '实木书桌 120cm', category: '家具', price: 899, stock: 20, image: IMG('p05.jpg'), description: '橡木贴面，带理线孔，可作电脑桌' },
  { id: 6, name: '静音加湿器 4L', category: '家电', price: 199, stock: 35, image: IMG('p06.jpg'), description: '夜间模式噪音低于 30 分贝，适合卧室' },
  { id: 7, name: '87 键机械键盘', category: '电脑', price: 329, stock: 45, image: IMG('p07.jpg'), description: '茶轴，白光背光，支持有线连接' },
  { id: 8, name: '轻量跑步鞋', category: '鞋子', price: 459, stock: 30, image: IMG('p08.jpg'), description: '轻量网面，中底回弹，日常慢跑' },
  { id: 9, name: '快充数据线 1.5m', category: '手机', price: 39.9, stock: 150, image: IMG('p09.jpg'), description: '支持 66W 快充，编织线身耐弯折' },
  { id: 10, name: '中性笔 12 支装', category: '学习用品', price: 19.9, stock: 200, image: IMG('p10.jpg'), description: '0.5mm 黑色墨水，书写顺滑' }
]

const CATEGORY_ORDER = ['学习用品', '日用品', '衣服', '食品', '家具', '家电', '电脑', '鞋子', '手机']

const KEY_USERS = 'suibe-demo-users'
const KEY_SESSION = 'suibe-demo-session'
const KEY_CARTS = 'suibe-demo-carts'

const USERNAME_RE = /^[A-Za-z0-9_\u4e00-\u9fa5.-]{3,32}$/

function read(key, fallback) {
  try {
    const raw = window.localStorage.getItem(key)
    return raw ? JSON.parse(raw) : fallback
  } catch (e) {
    return fallback
  }
}

function write(key, value) {
  try {
    window.localStorage.setItem(key, JSON.stringify(value))
  } catch (e) {
    /* 隐私模式下存不了就只保留在内存里，刷新即重置 */
  }
}

function seed() {
  const users = read(KEY_USERS, null)
  if (!users) {
    write(KEY_USERS, [{ id: 1, username: 'demo', password: 'demo123456' }])
  }
  if (!read(KEY_CARTS, null)) {
    write(KEY_CARTS, {})
  }
}

function users() {
  return read(KEY_USERS, [])
}

function currentUser() {
  const name = read(KEY_SESSION, null)
  if (!name) return null
  return users().find((u) => u.username === name) || null
}

function carts() {
  return read(KEY_CARTS, {})
}

function saveCart(username, rows) {
  const all = carts()
  all[username] = rows
  write(KEY_CARTS, all)
}

function cartRows(username) {
  return carts()[username] || []
}

function round2(n) {
  return Math.round(n * 100) / 100
}

/** 把 cart_items 行拼成前端需要的结构：带上商品名、价格、库存、小计 */
function buildCart(username) {
  const rows = cartRows(username)
  const items = rows
    .map((row) => {
      const product = PRODUCTS.find((p) => p.id === row.product_id)
      if (!product) return null
      return {
        id: row.id,
        product_id: product.id,
        name: product.name,
        category: product.category,
        image: product.image,
        price: product.price,
        stock: product.stock,
        quantity: row.quantity,
        subtotal: round2(product.price * row.quantity)
      }
    })
    .filter(Boolean)

  return {
    code: 200,
    items,
    total_quantity: items.reduce((sum, i) => sum + i.quantity, 0),
    total_amount: round2(items.reduce((sum, i) => sum + i.subtotal, 0))
  }
}

function fail(status, msg) {
  const error = new Error(msg)
  error.isAxiosError = true
  error.response = { status, statusText: String(status), data: { code: status, msg }, headers: {}, config: {} }
  return Promise.reject(error)
}

function ok(data, status = 200) {
  return Promise.resolve({ data, status, statusText: 'OK', headers: {}, config: {}, request: {} })
}

function requireLogin() {
  const user = currentUser()
  if (!user) {
    return { error: fail(401, '请先登录') }
  }
  return { user }
}

/** 真正的模拟路由：按 url + method 分发 */
function handle(method, url, params, body) {
  seed()
  const path = url.replace(/^https?:\/\/[^/]+/, '').split('?')[0]

  // ---- 账号 ----
  if (path === '/api/me' && method === 'get') {
    const user = currentUser()
    if (!user) return fail(401, '未登录')
    return ok({ code: 200, user: { id: user.id, username: user.username } })
  }

  if (path === '/api/login' && method === 'post') {
    const { username = '', password = '' } = body || {}
    const user = users().find((u) => u.username === username)
    if (!user || user.password !== password) return fail(401, '用户名或密码错误')
    write(KEY_SESSION, user.username)
    return ok({ code: 200, msg: '登录成功', user: { id: user.id, username: user.username } })
  }

  if (path === '/api/register' && method === 'post') {
    const { username = '', password = '' } = body || {}
    if (!USERNAME_RE.test(username)) return fail(400, '用户名需 3-32 位，可包含字母、数字、下划线、中文、点或横线')
    if (password.length < 6 || password.length > 64) return fail(400, '密码长度需在 6-64 位之间')
    const all = users()
    if (all.some((u) => u.username === username)) return fail(409, '该用户名已被注册')
    all.push({ id: Date.now(), username, password })
    write(KEY_USERS, all)
    return ok({ code: 201, msg: '注册成功，请登录' }, 201)
  }

  if (path === '/api/logout' && method === 'post') {
    write(KEY_SESSION, null)
    return ok({ code: 200, msg: '已退出登录' })
  }

  // ---- 商品 ----
  if (path === '/api/products/categories' && method === 'get') {
    const counts = {}
    PRODUCTS.forEach((p) => {
      counts[p.category] = (counts[p.category] || 0) + 1
    })
    const items = CATEGORY_ORDER.filter((c) => counts[c]).map((c) => ({ name: c, count: counts[c] }))
    return ok({ code: 200, items })
  }

  if (path === '/api/products' && method === 'get') {
    const category = (params && params.category) || ''
    const keyword = ((params && params.q) || '').trim()
    const limit = Math.min(Number((params && params.limit) || 20), 50)
    const offset = Math.max(Number((params && params.offset) || 0), 0)

    let list = PRODUCTS.slice()
    if (category) list = list.filter((p) => p.category === category)
    if (keyword) {
      const lower = keyword.toLowerCase()
      list = list.filter((p) => p.name.toLowerCase().includes(lower) || p.description.toLowerCase().includes(lower))
    }
    const total = list.length
    return ok({ code: 200, total, limit, offset, items: list.slice(offset, offset + limit) })
  }

  const detail = path.match(/^\/api\/products\/(\d+)$/)
  if (detail && method === 'get') {
    const product = PRODUCTS.find((p) => p.id === Number(detail[1]))
    if (!product) return fail(404, '商品不存在')
    return ok({ code: 200, item: product })
  }

  // ---- 购物车 ----
  if (path === '/api/cart' && method === 'get') {
    const { user, error } = requireLogin()
    if (error) return error
    return ok(buildCart(user.username))
  }

  if (path === '/api/cart' && method === 'post') {
    const { user, error } = requireLogin()
    if (error) return error
    const productId = Number((body && body.product_id) || 0)
    const quantity = Number((body && body.quantity) || 1)
    const product = PRODUCTS.find((p) => p.id === productId)
    if (!product) return fail(404, '商品不存在或已下架')
    if (!Number.isInteger(quantity) || quantity < 1) return fail(400, '数量不合法')

    const rows = cartRows(user.username)
    const existing = rows.find((r) => r.product_id === productId)
    const current = existing ? existing.quantity : 0
    const target = Math.min(current + quantity, product.stock, 99)
    let msg = '已加入购物车'
    if (target < current + quantity) msg = `库存有限，已按 ${target} 件加入购物车`

    if (existing) {
      existing.quantity = target
    } else {
      rows.push({ id: Date.now(), product_id: productId, quantity: target })
    }
    saveCart(user.username, rows)
    return ok({ ...buildCart(user.username), msg })
  }

  const cartItem = path.match(/^\/api\/cart\/(\d+)$/)
  if (cartItem && method === 'put') {
    const { user, error } = requireLogin()
    if (error) return error
    const rows = cartRows(user.username)
    const row = rows.find((r) => r.id === Number(cartItem[1]))
    if (!row) return fail(404, '购物车中没有这件商品')
    const quantity = Number((body && body.quantity) || 0)
    const product = PRODUCTS.find((p) => p.id === row.product_id)

    if (quantity <= 0) {
      saveCart(user.username, rows.filter((r) => r.id !== row.id))
      return ok({ ...buildCart(user.username), msg: '已移出购物车' })
    }
    if (!Number.isInteger(quantity)) return fail(400, '数量不合法')

    const target = Math.min(quantity, product ? product.stock : quantity, 99)
    row.quantity = target
    saveCart(user.username, rows)
    const msg = target < quantity ? `库存有限，已调整为 ${target} 件` : '数量已更新'
    return ok({ ...buildCart(user.username), msg })
  }

  if (cartItem && method === 'delete') {
    const { user, error } = requireLogin()
    if (error) return error
    const rows = cartRows(user.username)
    const next = rows.filter((r) => r.id !== Number(cartItem[1]))
    if (next.length === rows.length) return fail(404, '购物车中没有这件商品')
    saveCart(user.username, next)
    return ok({ ...buildCart(user.username), msg: '已删除' })
  }

  if (path === '/api/cart' && method === 'delete') {
    const { user, error } = requireLogin()
    if (error) return error
    saveCart(user.username, [])
    return ok({ ...buildCart(user.username), msg: '购物车已清空' })
  }

  return fail(404, '演示模式没有这个接口')
}

/** 给 axios 实例用的 adapter：签名与真实 adapter 一致 */
export function demoAdapter(config) {
  const method = (config.method || 'get').toLowerCase()
  let body = {}
  try {
    body = typeof config.data === 'string' ? JSON.parse(config.data || '{}') : config.data || {}
  } catch (e) {
    body = {}
  }
  return handle(method, config.url || '', config.params || {}, body)
}

export const isDemo = process.env.VUE_APP_DEMO === '1'
