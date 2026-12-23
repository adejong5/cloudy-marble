import DefaultTheme from 'vitepress/theme-without-fonts'
import '@fontsource-variable/archivo/wdth.css'
import './style.css'
import Home from './Home.vue'
import Viewer from './Viewer.vue'
import Downloads from './Downloads.vue'
import Status from './Status.vue'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('Home', Home)
    app.component('Viewer', Viewer)
    app.component('Downloads', Downloads)
    app.component('Status', Status)
  }
}
