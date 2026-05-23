const api = require('../../utils/api.js');

Page({
  data: {
    loading: false
  },

  startGame() {
    if (this.data.loading) return;

    this.setData({ loading: true });
    wx.showLoading({ title: '加载中...' });

    api.startGame().then(res => {
      wx.hideLoading();
      this.setData({ loading: false });

      if (res.success) {
        wx.navigateTo({
          url: `/pages/game/game?session_id=${res.session_id}`
        });
      } else {
        wx.showToast({
          title: res.message || '启动失败',
          icon: 'none'
        });
      }
    }).catch(err => {
      wx.hideLoading();
      this.setData({ loading: false });
      console.error('启动游戏失败:', err);
      wx.showToast({
        title: '网络错误，请检查后端服务',
        icon: 'none',
        duration: 3000
      });
    });
  }
});
