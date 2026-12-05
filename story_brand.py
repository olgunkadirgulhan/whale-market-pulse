"""Hikâye kanalı markası (2026-12-05): banner (story/brand/banner_base.jpg + kanal adı) + açıklama + anahtar kelimeler.
python story_brand.py   (env: BRAND_DESC, BRAND_KW). Profil resmi API ile değiştirilemez → kullanıcı Studio'dan yükler."""
import os
from PIL import Image, ImageDraw, ImageFont
from googleapiclient.http import MediaFileUpload
import shortkit as K

yt = K.yt_client()
ch = yt.channels().list(part='snippet,brandingSettings', mine=True).execute()['items'][0]
title = ch['snippet']['title']
print('CHANNEL_TITLE', title)

# banner: güvenli alan ortada 1546x423 → yazı ortada, yarı saydam koyu şerit
B = Image.open('story/brand/banner_base.jpg').convert('RGBA')
ov = Image.new('RGBA', B.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
d.rounded_rectangle((2560 // 2 - 800, 1440 // 2 - 230, 2560 // 2 + 800, 1440 // 2 + 230), 60, fill=(20, 24, 48, 190))
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
size = 150
while size > 60:
    f = ImageFont.truetype(F, size)
    if d.textlength(title, font=f) <= 1450: break
    size -= 6
d.text((1280, 670), title, font=f, fill='white', anchor='mm', stroke_width=6, stroke_fill=(20, 24, 48))
sub = ImageFont.truetype(F, 44)
d.text((1280, 790), 'True stories from history & science · 2 new cartoons daily', font=sub, fill=(255, 214, 102), anchor='mm')
out = Image.alpha_composite(B, ov).convert('RGB'); out.save('story/work_banner.jpg', quality=90)

r = yt.channelBanners().insert(media_body=MediaFileUpload('story/work_banner.jpg', mimetype='image/jpeg')).execute()
b = ch.get('brandingSettings', {}); b.setdefault('channel', {})
b['channel']['description'] = os.environ['BRAND_DESC']
b['channel']['keywords'] = ' '.join(f'"{k.strip()}"' if ' ' in k.strip() else k.strip() for k in os.environ['BRAND_KW'].split(','))
b['channel']['defaultLanguage'] = 'en'; b['channel'].pop('unsubscribedTrailer', None); b.pop('hints', None)
b.setdefault('image', {})['bannerExternalUrl'] = r['url']
yt.channels().update(part='brandingSettings', body={'id': ch['id'], 'brandingSettings': b}).execute()
print('✓ banner + açıklama + anahtar kelimeler')
