import os
import json
from django.core.management.base import BaseCommand
from game.models import Idiom
from pypinyin import lazy_pinyin


class Command(BaseCommand):
    help = '从JSON文件导入成语数据'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            default='data/idioms.json',
            help='成语数据JSON文件路径'
        )

    def handle(self, *args, **options):
        file_path = options['file']
        if not os.path.isabs(file_path):
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            file_path = os.path.join(base_dir, file_path)

        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f'文件不存在: {file_path}'))
            return

        with open(file_path, 'r', encoding='utf-8') as f:
            idioms_data = json.load(f)

        self.stdout.write(f'准备导入 {len(idioms_data)} 条成语数据...')

        success_count = 0
        skip_count = 0
        error_count = 0

        for item in idioms_data:
            word = item.get('word', '').strip()
            if not word or len(word) < 4:
                skip_count += 1
                continue

            if Idiom.objects.filter(word=word).exists():
                skip_count += 1
                continue

            try:
                pinyin = ' '.join(lazy_pinyin(word))
                first_char = word[0]
                last_char = word[-1]
                first_pinyin = lazy_pinyin(first_char)[0]
                last_pinyin = lazy_pinyin(last_char)[0]

                Idiom.objects.create(
                    word=word,
                    pinyin=pinyin,
                    first_char=first_char,
                    last_char=last_char,
                    first_pinyin=first_pinyin,
                    last_pinyin=last_pinyin,
                    meaning=item.get('meaning', ''),
                    example=item.get('example', '')
                )
                success_count += 1
                if success_count % 50 == 0:
                    self.stdout.write(f'已导入 {success_count} 条...')
            except Exception as e:
                error_count += 1
                self.stdout.write(self.style.ERROR(f'导入「{word}」失败: {e}'))

        self.stdout.write(self.style.SUCCESS(
            f'\n导入完成！成功: {success_count} 条, 跳过: {skip_count} 条, 失败: {error_count} 条'
        ))
