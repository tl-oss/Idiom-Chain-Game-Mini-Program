App({
  globalData: {
    baseUrl: 'http://127.0.0.1:8000/api',
    sessionId: ''
  },

  onLaunch() {
    let sessionId = wx.getStorageSync('sessionId');
    if (!sessionId) {
      sessionId = this.generateSessionId();
      wx.setStorageSync('sessionId', sessionId);
    }
    this.globalData.sessionId = sessionId;
  },

  generateSessionId() {
    return 'wx_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
  }
});
