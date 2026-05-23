from django.db import models
from pypinyin import lazy_pinyin


class Idiom(models.Model):
    word = models.CharField(max_length=20, unique=True, verbose_name='成语')
    pinyin = models.CharField(max_length=100, verbose_name='拼音')
    first_char = models.CharField(max_length=5, verbose_name='首字')
    last_char = models.CharField(max_length=5, verbose_name='尾字')
    first_pinyin = models.CharField(max_length=50, verbose_name='首字拼音')
    last_pinyin = models.CharField(max_length=50, verbose_name='尾字拼音')
    meaning = models.TextField(blank=True, verbose_name='释义')
    example = models.TextField(blank=True, verbose_name='示例')

    class Meta:
        db_table = 'idiom'
        verbose_name = '成语'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['first_char']),
            models.Index(fields=['last_char']),
            models.Index(fields=['first_pinyin']),
            models.Index(fields=['last_pinyin']),
        ]

    def __str__(self):
        return self.word

    def save(self, *args, **kwargs):
        if not self.first_char:
            self.first_char = self.word[0]
        if not self.last_char:
            self.last_char = self.word[-1]
        if not self.pinyin:
            self.pinyin = ' '.join(lazy_pinyin(self.word))
        if not self.first_pinyin:
            self.first_pinyin = lazy_pinyin(self.word[0])[0]
        if not self.last_pinyin:
            self.last_pinyin = lazy_pinyin(self.word[-1])[0]
        super().save(*args, **kwargs)


class GameSession(models.Model):
    session_id = models.CharField(max_length=64, unique=True, verbose_name='会话ID')
    current_idiom = models.ForeignKey(Idiom, on_delete=models.PROTECT, verbose_name='当前成语')
    history = models.JSONField(default=list, verbose_name='历史记录')
    score = models.IntegerField(default=0, verbose_name='得分')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'game_session'
        verbose_name = '游戏会话'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.session_id} - {self.current_idiom.word}'
