// Sky combat settings for the self-hosted build.
window.SKY_CONFIG = {
  // Free Cesium ion token (https://ion.cesium.com/tokens). With it you get real 3D terrain
  // (Cesium World Terrain) and Bing aerial imagery. Restrict the token to your domain in the ion dashboard.
  ionToken: '',

  // Google Photorealistic 3D Tiles through Cesium ion (needs ionToken). Heavy on phones.
  photoreal: false,

  // Imagery used when there is no ionToken: EOX Sentinel-2 cloudless.
  // 2018+ layers are free for NON-commercial use; for commercial use switch to 's2cloudless_3857'
  // (the 2016 layer, CC BY 4.0) and update s2Credit to match the year.
  s2Layer: 's2cloudless-2024_3857',
  s2Credit: '<a href="https://s2maps.eu" target="_blank" rel="noopener">Sentinel-2 cloudless - https://s2maps.eu</a> by <a href="https://eox.at" target="_blank" rel="noopener">EOX IT Services GmbH</a> (Contains modified Copernicus Sentinel data 2024)',

  // CesiumJS build (loaded only when you pick "Real world")
  cesium: 'https://cdn.jsdelivr.net/npm/cesium@1.148.1/Build/Cesium/'
};
