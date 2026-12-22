import {readFileSync} from 'node:fs'
const groups=JSON.parse(readFileSync(new URL('../../tools/nav.json',import.meta.url),'utf8'))
const link=(text,link)=>({text,link})
const base = process.argv.includes('build') || process.env.NODE_ENV === 'production'
  ? '/Wind-Turbine-Blade-Defect-Detection/' : '/'

export default {
 base,
 markdown: {
  config(md) {
   if (base === '/') return
   for (const kind of ['html_block', 'html_inline']) {
    const render = md.renderer.rules[kind]
    md.renderer.rules[kind] = (...args) => render(...args).replace(
     /(<iframe\b[^>]*?\ssrc=["'])(\/(?!\/)[^"']*)/gi,
     (_, prefix, url) => prefix + (url.startsWith(base) ? url : base + url.slice(1))
    )
   }
  }
 },
 title:"叶片检测手册",description:"从一张真实叶片照片开始",lang:"zh-CN",
 themeConfig:{
  nav:[link('快速开始','/start'),link('开发者','/architecture'),link('排错','/faq'),link('v1.1.1','/sources'),link('下载','https://github.com/Ljonjon/Wind-Turbine-Blade-Defect-Detection/releases/latest')],
  socialLinks:[{icon:'github',link:'https://github.com/Ljonjon/Wind-Turbine-Blade-Defect-Detection',ariaLabel:'GitHub 项目仓库'}],
  sidebar:groups.map(([text,g])=>({text,items:Object.entries(g).map(([name,title])=>link(title,name==='index'?'/':'/'+name))})),
  outline:{label:"本页导读",level:[2,3]},search:{
   provider:"local",
   options:{translations:{
    button:{buttonText:"搜索文档",buttonAriaLabel:"搜索文档"},
    modal:{
     displayDetails:"显示详情",resetButtonTitle:"清空搜索",backButtonTitle:"关闭搜索",
     noResultsText:"没有找到相关内容",
     footer:{selectText:"打开",navigateText:"选择",closeText:"关闭"}
    }
   }}
  },
  docFooter:{prev:"上一页",next:"下一页"},sidebarMenuLabel:"目录",returnToTopLabel:"回到顶部"
 }
}
