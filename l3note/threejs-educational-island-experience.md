---
name: threejs-educational-island
version: 1.0.0
description: >-
  使用 Three.js 製作可互動的教育課程島嶼網頁：包含漂浮島、海面、草原景觀、蒙古包、行走人物、海洋生物、拍岸浪花、白雲、太陽，以及阻擋地圖操作的 PPT 式重點內容面板。
triggers:
  - 使用者要製作 Three.js 教育地圖或互動課程島
  - 使用者要把歷史、地理、自然科教材轉成可點擊的 3D 網頁
  - 使用者要求漂浮島、海洋生物、雲朵、太陽、浪花或 PPT 式內容頁
  - 使用者需要將 Markdown 教材轉成互動式網頁內容
---

# Three.js 教育課程島製作經驗文件

## 1. 文件目的

本文件整理一個「教育課程島」Three.js 網頁的完整製作方法，讓另一個 AI 或開發者閱讀後，可以：

1. 從零建立類似的互動 3D 教學地圖。
2. 將教材的章節階層轉成父島、子島與小標島。
3. 加入草原、蒙古包、人物、橋、海洋生物與自然環境動畫。
4. 建立置中的 PPT 式重點內容頁，並在開啟時鎖定地圖互動。
5. 將既有 HTML 專案安全地修改，而不破壞第三方 vendor 程式庫。
6. 完成語法檢查、互動檢查與視覺回歸測試。

本文件以繁體中文內容為主，適合國小、國中歷史、地理、自然科或跨領域教材。

---

## 2. 建議的專案結構

```text
project/
├─ island.html                 # 主要網頁與 Three.js 程式
├─ island.v1.html              # 修改前備份，永遠不要直接覆蓋
├─ threejs-educational-island-experience.md
├─ vendor/
│  ├─ three.min.js              # 第三方檔案，不修改
│  └─ OrbitControls.js          # 第三方檔案，不修改
├─ 01_教材圖片.jpeg
├─ 02_教材圖片.jpeg
└─ 教材重點整理.md
```

### 必守原則

- `vendor/` 內的檔案只引用、不修改。
- 修改前先複製備份，例如 `island.v1.html`。
- 不要將測試截圖、臨時 JS、測試腳本留在正式專案中。
- 所有教材圖片使用相對路徑，避免換電腦後失效。
- HTML、CSS、JavaScript 儘量集中在單一檔案，方便部署與分享；若專案變大，再拆分檔案。

---

## 3. 整體設計目標

### 3.1 視覺目標

採用「白天草原群島」風格：

- 淺藍天空與青藍海面。
- 綠色草原島嶼。
- 島嶼下半部沉入水面，呈現漂浮感。
- 島上有蒙古包、樹木、灌木、草叢與行走人物。
- 海中有鯨魚、鯊魚與飛魚。
- 島邊有泡沫圈、擴散浪紋與小水花。
- 低角度時看得到白雲與太陽，高角度全景時不讓天空元素干擾閱讀。

### 3.2 互動目標

- 使用者可以拖曳旋轉、滾輪縮放。
- 點擊島嶼後，鏡頭平滑移動到該島。
- 同時打開一個置中的重點內容面板。
- 面板開啟時，地圖不可點擊，避免誤觸其他島嶼。
- 面板關閉後，才能選擇另一座島。
- 內容較多時以多頁 PPT 形式閱讀，而不是讓使用者在側欄中一直捲動。
- 支援按鈕、鍵盤左右鍵、Esc 與手機畫面。

---

## 4. 教材資料模型

先把教材整理成樹狀資料。每一個節點就是一座島或一個內容頁。

```js
const DATA = {
  id: 'root',
  title: '宋元多民族並立的時期',
  level: 0,
  body: '<p>本課介紹宋、遼、西夏、金、元之間的互動。</p>',
  children: [
    {
      id: '3-1',
      title: '國際對抗與征服',
      level: 1,
      body: '<ul><li>北宋與周邊民族的關係</li></ul>',
      children: [
        {
          id: '3-1-1',
          title: '北宋建立',
          level: 2,
          body: '<p>教材內容……</p>'
        }
      ]
    },
    {
      id: '3-2',
      title: '經濟貿易',
      level: 1,
      body: '<p>宋元時期的經濟與貿易發展。</p>'
    }
  ]
};
```

### 建議欄位

| 欄位 | 用途 |
|---|---|
| `id` | 唯一識別碼，供點擊、路徑與面板導航使用 |
| `title` | 島嶼標籤與面板標題 |
| `level` | 決定島嶼大小、子節點數量與鏡頭距離 |
| `body` | HTML 格式重點內容 |
| `children` | 子島資料 |
| `x`, `z` | 由版面配置函式計算，不建議手動散落設定 |

### 資料設計注意事項

- `id` 必須唯一，不能同時使用 `3-1` 與另一個相同 ID。
- `body` 內的 HTML 只放教材內容，不要把版面控制邏輯混進資料。
- 圖片可使用 `<img src="01_教材圖片.jpeg" alt="圖說">`。
- 可用 `<span class="key">關鍵詞</span>` 標記重要詞彙。
- 子節點順序會影響 PPT 頁面順序，建立資料時要先決定教學順序。

---

## 5. 場景初始化

### 5.1 固定白天，不做日夜循環

教材展示頁通常需要穩定、明亮且容易閱讀的畫面。不要加入會改變整體亮度的日夜循環，避免文字、標籤與島嶼顏色在不同時間難以閱讀。

```js
const SKY_TOP = '#4f9fd8';
const SKY_BOTTOM = '#cfe9f6';
const FOG_COLOR = '#cfe9f6';
const SEA_Y = -2.2;

scene.background = new THREE.Color(SKY_BOTTOM);
scene.fog = new THREE.FogExp2(FOG_COLOR, 0.0016);

renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.84;

scene.add(new THREE.HemisphereLight('#dcefff', '#7d9a5e', 0.4));

const sun = new THREE.DirectionalLight('#fff8e6', 0.74);
sun.position.set(-46, 84, 42);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
scene.add(sun);
```

### 5.2 相機與 OrbitControls

```js
camera.position.set(0, 70, 92);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.minDistance = 24;
controls.maxDistance = 190;
controls.minPolarAngle = 0.18;
controls.maxPolarAngle = Math.PI * 0.47;
controls.target.set(0, 0, -10);
```

`maxPolarAngle` 不要允許相機完全鑽入海面下，否則使用者可能看到島嶼底座、橋的背面或非預期的地下幾何。

---

## 6. 天空與海面

### 6.1 天空穹頂

使用反向球體包住場景，以 Shader 依高度插值天空顏色：

```js
const geo = new THREE.SphereGeometry(430, 32, 20);
const material = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  depthWrite: false,
  uniforms: {
    uTop: { value: new THREE.Color(SKY_TOP) },
    uBottom: { value: new THREE.Color(SKY_BOTTOM) }
  },
  vertexShader: `
    varying float vY;
    void main(){
      vY = position.y;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform vec3 uTop;
    uniform vec3 uBottom;
    varying float vY;
    void main(){
      float h = clamp(vY / 430.0 * 1.4 + 0.15, 0.0, 1.0);
      gl_FragColor = vec4(mix(uBottom, uTop, pow(h, 0.75)), 1.0);
    }
  `
});
```

### 6.2 海面波浪

海面用大型 PlaneGeometry 加 Shader 做緩慢波動。海面必須是**不透明**，才能遮住島嶼下方不希望顯示的幾何。

```js
const seaGeo = new THREE.PlaneGeometry(900, 900, 140, 140);
const seaMat = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 },
    uColorA: { value: new THREE.Color('#1a6f93') },
    uColorB: { value: new THREE.Color('#43a9bd') }
  },
  // vertex shader 以 sin/cos 讓頂點產生低幅度波動
  // fragment shader 依距離與時間產生海水色差
});

const sea = new THREE.Mesh(seaGeo, seaMat);
sea.rotation.x = -Math.PI / 2;
sea.position.y = SEA_Y;
scene.add(sea);
```

#### 海面設計注意事項

- 波浪幅度要小，否則島邊泡沫會像漂浮在空中。
- 海面不透明，避免看見岩石底座穿透水面。
- 使用世界座標或大尺度座標計算波紋，避免島嶼移動時水紋跟著島走。
- `uTime` 每幀更新，但不可讓動畫速度過快，以免影響文字閱讀。

---

## 7. 漂浮島嶼的幾何設計

### 7.1 為什麼不能只用圓柱

單一圓柱會讓島嶼像一個切平的蛋糕，且水下部分容易完整露出。建議分成：

1. 上方草地圓柱。
2. 薄的草皮層。
3. 泥土層。
4. 向下延伸的倒錐形岩石底座。
5. 水線上的泡沫與浪花。

```js
const R = islandRadius[node.level];
const H = islandHeight[node.level];
const topY = H / 2 + 0.08;

addMesh(group,
  new THREE.CylinderGeometry(R, R * 0.87, H, 40),
  grassColor
);

addMesh(group,
  new THREE.CylinderGeometry(R * 0.99, R * 0.99, 0.16, 40),
  grassTopColor,
  0, H / 2, 0
);

addMesh(group,
  new THREE.CylinderGeometry(R * 0.87, R * 0.78, 0.5, 32),
  soilColor,
  0, -H / 2 - 0.1, 0
);

const coneH = R * 1.6;
const baseY = -H / 2 - coneH / 2;
const base = addMesh(group,
  new THREE.ConeGeometry(R * 0.8, coneH, 18),
  rockColor,
  0, baseY, 0
);
base.rotation.z = Math.PI;
```

### 7.2 水下隱藏的核心原則

不要只把水下幾何刪除，也不要只靠透明水面遮蔽。最穩定的方法是：

- 海面放在固定 `SEA_Y`。
- 島嶼底座向下延伸，視覺上確實進入水中。
- 底座逐漸變窄，減少水面下外露面積。
- 海面使用不透明材質。
- 讓相機不能進到海面下。

這樣既能表現「島嶼浮在海上」，又不會看到完整的地下模型。

---

## 8. 草原、蒙古包與人物

### 8.1 草原色彩

使用多個接近的綠色，讓不同島嶼有自然變化，但不要每一根草都使用完全隨機顏色。

```js
const grassPalette = [
  '#5a9b2c', '#64a434', '#528f28', '#6fae3d', '#5e9f30'
];
const soilColor = '#a5854f';
const rockColor = '#8f8580';
const yurtWallColor = '#f2e8d2';
const yurtRoofColor = '#ddd0ad';
const yurtBandColor = '#b4552f';
```

可用節點座標產生穩定的色彩索引：

```js
const ci = Math.abs(Math.round(node.x * 7 + node.z * 13))
  % grassPalette.length;
```

### 8.2 蒙古包模型

蒙古包應由多個簡單幾何組合：

- 圓柱形白色牆面。
- 圓錐形屋頂。
- Torus 屋簷圈。
- 頂部天窗或冠飾。
- 紅褐色腰帶。
- 朝向島外的木門。

```js
function makeYurt(parent, x, z, y, scale, faceAngle) {
  const g = new THREE.Group();
  g.position.set(x, y, z);
  g.rotation.y = faceAngle;

  const wall = new THREE.Mesh(
    new THREE.CylinderGeometry(.52 * scale, .56 * scale,
      .44 * scale, 20),
    mat('#f2e8d2')
  );
  wall.position.y = .22 * scale;
  g.add(wall);

  const roof = new THREE.Mesh(
    new THREE.ConeGeometry(.72 * scale, .62 * scale, 22),
    mat('#ddd0ad')
  );
  roof.position.y = .75 * scale;
  g.add(roof);

  const door = new THREE.Mesh(
    new THREE.BoxGeometry(.22 * scale, .32 * scale, .06 * scale),
    mat('#6d4630')
  );
  door.position.set(0, .16 * scale, .53 * scale);
  g.add(door);

  parent.add(g);
  return g;
}
```

### 8.3 火柴人行走

人物不要直接改 Mesh 的 rotation，而要為手腳建立 pivot Group，再讓 pivot 擺動。

```js
const walker = {
  group,
  legL, legR, armL, armR,
  radius,
  topY,
  phase,
  speed,
  dir
};
walkers.push(walker);
```

每幀更新：

```js
for (const w of walkers) {
  const a = t * w.speed * w.dir + w.phase;
  const x = Math.cos(a) * w.radius;
  const z = Math.sin(a) * w.radius;
  const y = w.topY + Math.sin(t * 4 + w.phase) * 0.025;

  w.group.position.set(x, y, z);
  w.group.rotation.y = Math.atan2(
    Math.cos(a) * w.dir,
    -Math.sin(a) * w.dir
  );

  const swing = Math.sin(t * 7 + w.phase) * 0.45;
  w.legL.rotation.z = swing;
  w.legR.rotation.z = -swing;
  w.armL.rotation.z = -swing * 0.8;
  w.armR.rotation.z = swing * 0.8;
}
```

#### 人物注意事項

- 人物應沿島面外圈移動，不要穿過蒙古包或樹木。
- 小島只放 2 人，中島 3 人，主島 4 人即可。
- 以 `walkers` 集中管理，不要在每個島的函式中各自建立動畫迴圈。
- 人物比例要相對島嶼足夠大，否則遠景完全看不見。

---

## 9. 海洋生物

### 9.1 建模原則

低多邊形教育插畫不需要真實生物模型，只要抓住輪廓特徵：

| 生物 | 必須保留的特徵 |
|---|---|
| 鯨魚 | 大型身體、尾柄、尾鰭、背鰭、胸鰭、眼睛 |
| 鯊魚 | 細長魚身、大背鰭、尾鰭、側鰭 |
| 飛魚 | 細長身體、左右展開的透明翅、拋物線飛行 |

### 9.2 鯨魚巡航

```js
for (const whale of whales) {
  whale.angle += dt * whale.speed;
  whale.group.position.set(
    Math.cos(whale.angle) * whale.radius,
    SEA_Y - 0.05 + Math.sin(t * 0.8 + whale.phase) * 0.22,
    Math.sin(whale.angle) * whale.radius
  );

  whale.flukes.rotation.x =
    Math.sin(t * 1.9 + whale.phase) * 0.5;
}
```

鯨魚最好略高於完全水下的位置，讓背部、背鰭或尾巴能被看見；但不要整隻浮在水面上。

### 9.3 鯊魚巡游

鯊魚應在島嶼群內側，以較小半徑移動：

```js
shark.group.position.set(
  Math.cos(shark.angle) * shark.radius,
  SEA_Y + 0.35 + Math.sin(t * 1.6 + shark.phase) * 0.06,
  Math.sin(shark.angle) * shark.radius
);
```

鯊魚辨識度主要依靠大背鰭與深色輪廓，不要把身體做成太亮的藍色。

### 9.4 飛魚拋物線

飛魚必須分成「水中等待」與「空中飛行」兩種狀態：

```js
if (fish.fly > 0) {
  fish.fly -= dt;
  const p = 1 - Math.max(0, fish.fly) / fish.dur;

  const x = fish.from.x + (fish.to.x - fish.from.x) * p;
  const z = fish.from.z + (fish.to.z - fish.from.z) * p;
  const y = SEA_Y + 0.25 + Math.sin(Math.PI * p) * fish.height;

  fish.group.position.set(x, y, z);
  fish.group.rotation.x = -Math.cos(Math.PI * p) * 0.55;
}
```

使用 `Math.sin(Math.PI * p)` 的好處是起點與終點高度相同，中間自然抬升，適合飛魚跳躍。

### 9.5 水花

鯨魚、鯊魚、飛魚都可以共用 `spawnSplash(x, z, size)`。水花建議使用透明 RingGeometry，短時間放大並淡出。

另外，島邊的小水花適合使用 `InstancedMesh`，避免每座島建立大量獨立 Mesh：

```js
const splashMesh = new THREE.InstancedMesh(
  new THREE.SphereGeometry(1, 6, 4),
  new THREE.MeshBasicMaterial({
    color: '#f8feff',
    transparent: true,
    opacity: .9
  }),
  splashCount
);
```

更新 InstancedMesh 時要使用 `dummy.position.set(...)`，不是 `dummy.setPosition(...)`：

```js
const dummy = new THREE.Object3D();
dummy.position.set(x, y, z);
dummy.scale.set(s, s * .32, s);
dummy.updateMatrix();
mesh.setMatrixAt(i, dummy.matrix);
mesh.instanceMatrix.needsUpdate = true;
```

---

## 10. 波浪拍打島嶼

### 10.1 三層效果

單一白色圓環不夠像浪，建議疊加：

1. 固定水線泡沫圈：低透明度，輕微縮放脈動。
2. 3 圈擴散浪紋：由島邊向外放大，逐漸淡出。
3. 16 個左右的細小水花：沿水線跳動。

```js
for (let k = 0; k < 3; k++) {
  const material = new THREE.MeshBasicMaterial({
    color: '#f4fdff',
    transparent: true,
    opacity: 0,
    side: THREE.DoubleSide,
    depthWrite: false
  });

  const ring = new THREE.Mesh(
    new THREE.RingGeometry(.9, 1.0, 48),
    material
  );
  ring.rotation.x = -Math.PI / 2;
  ring.position.y = SEA_Y + 0.5;
  ring.scale.setScalar(waterRadius * 1.02);

  shoreRipples.push({
    mesh: ring,
    material,
    base: waterRadius * 1.02,
    phase: k * .5 + phase
  });
}
```

每幀：

```js
for (const ripple of shoreRipples) {
  const u = (t * .30 + ripple.phase) % 1;
  ripple.mesh.scale.setScalar(ripple.base * (1 + u * .65));
  ripple.material.opacity = (1 - u) * (1 - u) * .75;
}
```

### 10.2 為什麼浪花要貼在水面上方

若 RingGeometry 完全與海面共平面，容易出現 z-fighting；把泡沫放在 `SEA_Y + 0.4` 至 `SEA_Y + 0.5`，並設定 `depthWrite:false`，可以穩定呈現白色浪花。

---

## 11. 白雲與太陽

### 11.1 白雲使用 Sprite，不要使用扁平球體

低角度看扁平球體時，雲會像漂浮的白色圓盤。較好的方式是使用 canvas 產生柔邊雲朵貼圖，再套用 SpriteMaterial。

```js
function cloudTexture() {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 256;
  const ctx = canvas.getContext('2d');
  const g = ctx.createRadialGradient(128, 128, 20, 128, 128, 120);
  g.addColorStop(0, 'rgba(255,255,255,.92)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 256, 256);
  return new THREE.CanvasTexture(canvas);
}
```

建立雲朵時保存原始透明度：

```js
clouds.push({
  sprite,
  base: .35 + Math.random() * .2,
  angle,
  radius,
  speed
});
```

### 11.2 依相機角度顯示雲

全景俯視時，雲若仍顯示在畫面中，可能看起來像海面白斑。根據相機仰角控制雲的透明度：

```js
const distance = camera.position.distanceTo(controls.target);
const phi = Math.acos(THREE.MathUtils.clamp(
  (camera.position.y - controls.target.y) / distance,
  -1, 1
));

const visibility = THREE.MathUtils.smoothstep(
  phi,
  Math.PI * .34,
  Math.PI * .44
);

cloud.sprite.material.opacity = cloud.base * visibility;
cloud.sprite.visible = visibility > .02;
```

### 11.3 太陽

太陽可由兩個 Sprite 組成：

- 外圍柔和光暈。
- 中央白色或淡黃色核心。

太陽應放在低角度視野可見的位置，且透明度不要太高，避免蓋住標籤與島嶼。

經驗值：

- 光暈尺寸約 200–230。
- 光暈 opacity 約 0.30–0.38。
- 核心尺寸約 80–100。
- 使用 `AdditiveBlending`。

---

## 12. PPT 式重點內容面板

### 12.1 不使用傳統側欄

傳統右側抽屜容易讓內容擁擠，也會使畫面重心偏向右側。教學展示更適合置中的 Modal：

```css
#panel {
  position: fixed;
  left: 50%;
  top: 50%;
  width: min(1080px, 94vw);
  min-height: min(560px, 80dvh);
  max-height: min(880px, 92dvh);
  transform: translate(-50%, -50%) scale(.96);
  opacity: 0;
  pointer-events: none;
  z-index: 20;
}

#panel.open {
  transform: translate(-50%, -50%) scale(1);
  opacity: 1;
  pointer-events: auto;
}
```

### 12.2 遮罩必須攔截地圖操作

面板開啟時加入全螢幕遮罩：

```css
#backdrop {
  position: fixed;
  inset: 0;
  background: rgba(16, 38, 45, .42);
  opacity: 0;
  pointer-events: none;
  z-index: 18;
}

#backdrop.open {
  opacity: 1;
  pointer-events: auto;
}
```

關鍵不是只有視覺變暗，而是 `pointer-events:auto`。這會確實阻止使用者點到後面的島。

### 12.3 面板組成

建議由以下區域組成：

```text
┌─────────────────────────────┐
│ 主島 / 子島 · 頁碼       關閉 │
│ 標題                         │
│ 路徑：課程 > 3-2 > 經濟貿易   │
├──────────── 進度條 ──────────┤
│                             │
│ 文字重點       圖片 / 圖說    │
│                             │
├─────────────────────────────┤
│ 延伸重點按鈕   上一頁 下一頁   │
└─────────────────────────────┘
```

### 12.4 內容轉換

面板渲染時先做三件事：

1. 將 `<img>` 與相鄰 `.cap` 包成 `<figure>`。
2. 將連續的 `<figure>` 包成 `.figs` 圖片群組。
3. 如果有圖片，加上 `.has-media`，使用左右兩欄；沒有圖片則讓文字垂直置中。

```js
function decorateBody(html) {
  // 將圖片與圖片說明轉換為 figure / figcaption
  return html;
}

function groupFigures(body) {
  // 將連續 figure 包裝成 .figs
  return body;
}
```

### 12.5 自動圖片高度

圖片多張時不要讓每張圖片太高：

```js
const figureCount = body.querySelectorAll('figure').length;
body.style.setProperty(
  '--fig-h',
  figureCount > 1 ? '188px' : '360px'
);
```

這可以讓 1400×820 等常見視窗下，大部分內容不需要滾動。

### 12.6 頁面導航

使用同層兄弟節點做上一頁與下一頁：

```js
function siblingsOf(id) {
  // 找到同一父節點底下的節點
}

function slideStep(direction) {
  // direction = -1 或 1
  // 計算下一個節點並重新渲染面板
}
```

鍵盤行為：

- `Escape`：先關閉 lightbox，再關閉 panel。
- `ArrowLeft`：上一頁。
- `ArrowRight`：下一頁。

### 12.7 Lightbox

圖片點擊後放大，點擊背景或按 Esc 關閉。圖片本身要 `stopPropagation()`，避免點圖片時立刻關閉 lightbox。

---

## 13. 相機聚焦與動畫

### 13.1 聚焦島嶼

不同層級使用不同鏡頭距離：

- 根節點：遠距離，看到整體樹狀結構。
- 第一層：中距離，看到該區域與相鄰島嶼。
- 第二層：近距離，看到蒙古包、人物與內容細節。

```js
function focusCamera(node) {
  const distance = node.level === 0 ? 64
    : node.level === 1 ? 15
    : 10.5;

  const height = node.level === 0 ? 8
    : node.level === 1 ? 6.5
    : 6;

  // 依方向計算 camera 位置，並把 controls.target 設為節點位置
}
```

### 13.2 使用時間型收斂

不要使用固定百分比 lerp，因為低幀率或測試環境可能只移動一小段。使用與時間相關的收斂：

```js
const k = 1 - Math.exp(-dt * 6);
camera.position.lerp(targetPosition, k);
controls.target.lerp(targetLookAt, k);
```

這樣在不同 FPS 下會有較一致的鏡頭飛行效果。

### 13.3 面板與鏡頭順序

建議流程：

1. 點擊島嶼。
2. 立刻開啟遮罩與面板。
3. 啟動鏡頭飛行。
4. 面板開啟期間停用或忽略島嶼點擊。
5. 關閉面板後恢復地圖互動。

---

## 14. 互動鎖定的正確做法

```js
function select(id) {
  if (panel.classList.contains('open')) return;
  // 找節點、開啟 panel、聚焦相機
}

function openPanel() {
  backdrop.classList.add('open');
  panel.classList.add('open');
}

function closePanel() {
  panel.classList.remove('open');
  backdrop.classList.remove('open');
}
```

不要只依靠「使用者應該不會點到背景」的假設。必須同時做到：

- 面板外觀置中。
- 遮罩位於地圖上方、面板下方。
- 遮罩 `pointer-events:auto`。
- 選取函式在面板開啟時直接 return。
- 關閉面板後才恢復選取。

---

## 15. 性能與可維護性

### 15.1 幾何與材質共用

- 共用 SphereGeometry、CylinderGeometry。
- 以 `mat(color)` 快取材質。
- 草叢、水花等大量重複物件使用 InstancedMesh。
- 不要每幀建立 Geometry、Material 或 Texture。

### 15.2 動畫集中管理

推薦使用單一動畫入口：

```js
function animate() {
  requestAnimationFrame(animate);
  const dt = clock.getDelta();
  t += dt;

  seaMat.uniforms.uTime.value = t;
  updateWalkers(dt);
  updateSeaLife(dt);
  updateCamera(dt);
  controls.update();
  renderer.render(scene, camera);
}
```

不要為每一座島建立獨立 `requestAnimationFrame`。

### 15.3 隨機數的注意事項

`Math.random()` 適合產生初始分布，但若需要錄製影片、截圖回歸測試或多人看到完全相同畫面，應改用 seeded random。

```js
function seededRandom(seed) {
  const x = Math.sin(seed++) * 10000;
  return x - Math.floor(x);
}
```

---

## 16. 測試與驗證流程

### 16.1 語法檢查

單一 HTML 中最後一個 `<script>` 可以抽出後用 Node 檢查：

```bash
node -e "
const fs=require('fs');
const html=fs.readFileSync('island.html','utf8');
const m=[...html.matchAll(/<script>([\\s\\S]*?)<\\/script>/g)];
fs.writeFileSync('_check.js', m[m.length-1][1]);
"
node --check _check.js
rm _check.js
```

### 16.2 瀏覽器錯誤檢查

使用 Playwright 或其他 headless browser：

```js
const errors = [];
page.on('pageerror', error => errors.push(error.message));
await page.goto('file:///.../island.html');
await page.waitForTimeout(3000);
console.log(errors);
```

正式完成時應為空陣列。

### 16.3 必測畫面

至少檢查以下視角：

1. 全景俯視：所有島嶼、橋與標籤可辨識。
2. 中距離：蒙古包、樹木、人物可見。
3. 低角度：海平面、鯨魚、鯊魚、雲朵與太陽可見。
4. 島邊特寫：泡沫圈、擴散浪紋、水花可見。
5. 飛魚特寫：飛魚在空中時能辨識翅膀與拋物線。
6. 面板開啟：內容置中、圖片不溢出、地圖不可點擊。
7. 手機寬度：面板改為單欄，按鈕不被截斷。

### 16.4 互動測試

```text
[ ] 點擊主島會開啟重點頁
[ ] 點擊子島會顯示正確標題
[ ] 面板開啟時點擊背景不會選取其他島
[ ] Esc 能關閉面板
[ ] 左右鍵能切換同層頁面
[ ] 點擊圖片能開啟 lightbox
[ ] 再按 Esc 能先關閉 lightbox
[ ] 關閉面板後可以重新點擊島嶼
[ ] 沒有 pageerror
[ ] 沒有 vendor 檔案被修改
```

---

## 17. 常見問題與修正方式

### 問題：島嶼底部完全露出

原因：底座太寬、海面透明、海平面太低，或相機能看到水下。

修正：

- 使用向下變窄的倒錐底座。
- 提高 `SEA_Y`。
- 海面改為不透明。
- 限制 `controls.maxPolarAngle`。
- 在水線加入泡沫圈掩飾交界。

### 問題：雲看起來像白色圓盤

原因：使用扁平球體或平面幾何，低角度看出厚度與形狀。

修正：使用 canvas 柔邊貼圖的 Sprite，並依相機角度淡入。

### 問題：浪花閃爍

原因：浪花與海面共平面，產生 z-fighting。

修正：

```js
ring.position.y = SEA_Y + 0.5;
material.depthWrite = false;
```

### 問題：InstancedMesh 更新報錯

錯誤：`dummy.setPosition is not a function`

修正：`THREE.Object3D` 使用：

```js
dummy.position.set(x, y, z);
```

不是：

```js
dummy.setPosition(x, y, z);
```

### 問題：面板開啟時仍可點到島

原因：只有顯示面板，沒有遮罩或沒有設定 `pointer-events`。

修正：加入 `#backdrop`，並在 `select()` 開頭檢查 panel 狀態。

### 問題：低 FPS 時鏡頭停在半路

原因：使用固定比例的 lerp，測試截圖時等待時間不足。

修正：使用：

```js
1 - Math.exp(-dt * speed)
```

作為時間型收斂係數。

### 問題：天空太亮、島嶼發白

原因：曝光、太陽光、半球光同時過強。

修正順序：

1. 先調整 `renderer.toneMappingExposure`。
2. 再調整 DirectionalLight 強度。
3. 再調整 HemisphereLight 強度。
4. 最後才調整材質顏色。

---

## 18. 建議的實作順序

不要一開始就同時加入所有效果。推薦以下順序：

1. 建立教材資料樹。
2. 建立 Three.js renderer、camera、OrbitControls。
3. 建立海面與天空。
4. 建立主島、子島與橋。
5. 加入標籤與點擊選取。
6. 加入置中 PPT 面板與遮罩鎖定。
7. 加入草原、樹木、蒙古包與人物。
8. 加入水線泡沫與拍岸浪。
9. 加入鯨魚、鯊魚與飛魚。
10. 加入雲與太陽。
11. 做低角度、俯視、手機與面板測試。
12. 清理所有臨時檔案並重新做語法檢查。

每完成一個階段就截圖驗證，不要等到所有效果完成才找問題。

---

## 19. 可轉換成 Skill 的使用規格

另一個 AI 若要把本文件轉成可執行 Skill，可遵循以下規格。

### 觸發條件

當使用者提到以下內容時啟用：

- Three.js 教育地圖。
- 互動課程島、知識島、歷史島。
- 漂浮島嶼、海上地圖、草原島。
- 蒙古包、人物行走、鯨魚、鯊魚、飛魚。
- PPT 式重點頁、中心彈窗、教材圖片。
- 將 Markdown 教材轉成互動式 3D 網頁。

### Skill 應完成的工作

1. 檢查目前專案與既有 HTML。
2. 建議先建立備份檔案。
3. 讀取教材 Markdown，轉成階層式 `DATA`。
4. 保留既有 vendor 檔案不變。
5. 建立或修改 Three.js 場景。
6. 實作資料、視覺、互動與面板四個層次。
7. 執行語法檢查。
8. 執行 headless browser 互動測試。
9. 產生至少四種視角的截圖。
10. 清理測試暫存檔。
11. 回報修改檔案、測試結果與尚未處理的風險。

### 輸入資料

```text
- 教材 Markdown 或 HTML
- 既有 Three.js HTML
- 圖片素材
- 使用者指定的視覺風格
- 使用者指定的互動行為
```

### 輸出資料

```text
- 修改後的 island.html 或指定 HTML
- 保留的備份檔
- 可選的經驗文件 / Skill 文件
- 語法檢查結果
- 瀏覽器測試結果
- 必要的截圖或驗證摘要
```

### 不可違反的規則

- 不修改 `vendor/`。
- 不覆蓋使用者的備份檔。
- 不把測試錯誤當成完成。
- 面板開啟時一定要阻擋地圖點擊。
- 水下幾何不能以透明海面作為唯一遮蔽方案。
- 新增動畫必須接入同一個 `animate()` 迴圈。
- 任何修改後都要重新檢查語法與 pageerror。
- 若畫面效果未經截圖或瀏覽器確認，不要宣稱已完成。

---

## 20. 橋樑連接與坡度修正經驗

### 20.1 常見的橋樑錯誤

教育地圖中的橋樑不是單純把一個長方體放在兩座島之間。常見錯誤包括：

- 橋板方向錯誤，變成一條細長線。
- 橋的起點與終點距離島邊太遠，產生斷橋。
- 父島與子島高度不同，但橋面仍然維持水平。
- 橋欄杆沒有跟隨坡度，造成護欄懸空。
- 桥面只計算兩個節點中心距離，沒有扣除島嶼半徑。

### 20.2 正確的橋樑幾何

橋板應該是「橫向跨過橋寬、沿橋的前進方向逐片排列」：

```js
const board = new THREE.Mesh(
  // x 是橋寬，z 是橋前進方向
  new THREE.BoxGeometry(1.5, 0.12, 0.34),
  mat('#c9a878')
);
```

不要誤用：

```js
new THREE.BoxGeometry(0.34, 0.12, 1.5)
```

後者會讓橋變成長條窄梁，不像由木板拼成的步道。

### 20.3 依島頂高度計算橋面

父島與子島的橋接點要使用各自的島頂高度：

```js
const parentTop = islandHeight[parent.level] / 2 + 0.16;
const childTop = islandHeight[child.level] / 2 + 0.16;

const p = new THREE.Vector3(parent.x, parentTop, parent.z);
const c = new THREE.Vector3(child.x, childTop, child.z);

const horizontal = new THREE.Vector3(c.x - p.x, 0, c.z - p.z);
const length = horizontal.length();
const direction = horizontal.normalize();
const slope = Math.atan2(c.y - p.y, length);
```

木板中心的位置使用兩端高度線性插值：

```js
const u = (distance - start) / span;
board.position.set(
  p.x + direction.x * distance,
  THREE.MathUtils.lerp(p.y, c.y, u),
  p.z + direction.z * distance
);
```

木板與護欄都要使用相同坡度：

```js
board.rotation.set(-slope, angle, 0);
rail.rotation.set(-slope, angle, 0);
```

### 20.4 讓橋完全接到島

不要從島嶼半徑外再額外留出太大的空白：

```js
const start = islandRadius[parent.level] - 0.25;
const end = length - islandRadius[child.level] + 0.25;
```

讓橋的兩端略微插入島面，可以避免因為圓形島嶼邊緣、泡沫或視角造成視覺斷裂。這個插入量不宜太大，否則木板會穿入島中心。

### 20.5 橋樑測試重點

至少要檢查：

- 主島到第一層島是否接合。
- 第一層島到第二層島是否接合。
- 近距離看不到橋與島之間的藍色缺口。
- 低角度看橋面不會懸浮在島下。
- 護欄與橋面方向一致。
- 不同長度的橋都能正常排列木板。

---

## 21. 海天交界與整體審美修正經驗

### 21.1 直線邊界的來源

低角度觀看時，海天交界出現明顯直線，通常不是單一問題，而是以下因素共同造成：

1. 海面 PlaneGeometry 太小，看到平面的幾何邊緣。
2. 海面遠景顏色與天空底色差距太大。
3. Shader 在某一段距離突然套用霧色。
4. 天空穹頂底色接近白色，海面卻是深青色。
5. 海面與天空沒有共同的遠景霧色。

### 21.2 放大海面，避免看到幾何邊界

海面尺寸要大於相機可見範圍：

```js
const seaGeo = new THREE.PlaneGeometry(
  2600, 2600, 180, 180
);
```

如果只是把海面改成透明，並不能解決邊界問題，反而可能看見島嶼水下幾何。

### 21.3 海面使用獨立的海霧色

不要直接把天空的淺色 `FOG_COLOR` 套到海面遠景。天空偏白時，海面會在遠方突然變成一道白色橫線。海面應使用略帶藍灰的遠景顏色：

```js
uFogColor: {
  value: new THREE.Color('#acd5df')
},
uFogDensity: {
  value: 0.0016
}
```

天空底色也不應過度偏白，可使用海霧藍：

```js
const SKY_TOP = '#4f9fd8';
const SKY_BOTTOM = '#b7dce6';
const FOG_COLOR = '#b7dce6';
```

這樣天空、海面與霧氣會共享相近色相，但仍保有層次。

### 21.4 拉長海天顏色過渡

避免在短距離內完成由海水到霧色的轉換：

```glsl
float fogAmount = 1.0 - exp(
  -uFogDensity * uFogDensity * vDist * vDist
);

float horizon = smoothstep(20.0, 1500.0, vDist);

col = mix(
  col,
  uFogColor,
  max(clamp(fogAmount, 0.0, 1.0), horizon * 0.88)
);
```

核心原則：

- 近景保留海水的飽和度。
- 中景開始降低色彩對比。
- 遠景慢慢靠近海霧色。
- 不要在海平面附近突然切換成接近白色的色彩。

### 21.5 海天交界的視覺檢查

不要只用俯視角度檢查。必須額外測試：

```js
controls.target.set(0, 1, 0);
camera.position.set(92, 5, -85);
```

低角度畫面應符合：

- 看不到海面平面的外框。
- 海水遠方逐漸變淡，而不是突然變白。
- 天空底部與海面遠景色相接近。
- 仍然能分辨天空、海面與島嶼。
- 太陽與雲不會因霧色調整而消失。

### 21.6 整體審美調整順序

當畫面看起來「不自然」時，建議依以下順序調整，而不是同時亂改所有顏色：

1. 先確認幾何邊界是否被看見。
2. 再確認海面與島嶼的高度關係。
3. 再調整天空底色與海面遠景色。
4. 再調整霧的距離與過渡寬度。
5. 最後才調整曝光、太陽與材質飽和度。

這樣可以分辨問題是幾何、光照、材質還是 Shader 造成的。

---

## 22. 最終交付清單

```text
[ ] 已閱讀教材並建立 DATA 樹
[ ] 已保留原始 HTML 備份
[ ] 已確認 vendor 未修改
[ ] 已建立固定白天場景
[ ] 已建立不透明海面
[ ] 島嶼下半部確實沉入海中
[ ] 島邊有泡沫圈與擴散浪紋
[ ] 島上有蒙古包
[ ] 島上有人物行走
[ ] 海中有鯨魚與鯊魚
[ ] 有飛魚跳躍與水花
[ ] 低角度可看到白雲與太陽
[ ] 面板為置中 PPT 版面
[ ] 面板開啟時地圖不可操作
[ ] 支援上一頁、下一頁、Esc、左右鍵
[ ] 圖片支援 lightbox
[ ] 支援手機單欄版面
[ ] Node syntax check 通過
[ ] Playwright pageerror 為空
[ ] 已檢查俯視、中景、低角度、特寫
[ ] 橋板方向正確且完整接到兩座島
[ ] 橋面與護欄會跟隨不同島嶼高度自然傾斜
[ ] 低角度看不到海面平面外框
[ ] 海天交界沒有明顯白色直切線
[ ] 已刪除暫存測試檔
```

---

## 23. 結語

這類教育 3D 網頁的難點不只是「把物件放進 Three.js」，而是要同時處理：

- 教材結構是否清楚。
- 遠景與近景是否都看得懂。
- 互動是否會誤觸。
- 動畫是否不干擾閱讀。
- 海面、島底、浪花與相機是否互相配合。
- 圖片與文字是否能在固定視窗內完整呈現。
- 修改後是否可以被可靠地測試與維護。

最穩定的做法是把專案分成四個層次：

```text
資料層：DATA、教材、圖片、章節階層
場景層：島嶼、海面、天空、生物、環境物件
互動層：相機、點擊、面板、鍵盤、lightbox
驗證層：語法、截圖、pageerror、手機與回歸測試
```

只要依照這四層逐步實作，便能將一般 Markdown 教材轉成具有故事性、空間感與互動性的 Three.js 教學網頁。
