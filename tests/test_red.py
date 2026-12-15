import os
import tempfile
import unittest
from types import SimpleNamespace as N
from unittest.mock import AsyncMock, patch
from bot.regions import get_region, driver_groups, application_group, archive_group
from bot.handlers import start, brand

class RedTests(unittest.IsolatedAsyncioTestCase):
    def test_only_tashkent_and_menu(self):
        ctx=N(user_data={'region':'namangan'})
        self.assertEqual(get_region(ctx),'tashkent')
        labels=' '.join(b.text for row in start.main_keyboard().keyboard for b in row)
        self.assertNotIn('Hudud', labels)
        self.assertNotIn('Konkurs', labels)
        self.assertNotIn('Namangan', labels)
        self.assertEqual(driver_groups('tashkent'), ['-5495797837'])
        self.assertEqual(application_group('tashkent','brand'), '-5597315816')
        self.assertEqual(application_group('tashkent','spectre'), '-5156309847')
        self.assertEqual(archive_group('tashkent'), '-5516736983')

    async def test_start_shows_menu_immediately(self):
        msg=N(reply_text=AsyncMock())
        update=N(effective_chat=N(type='private'), effective_message=msg, effective_user=N(id=9))
        ctx=N(user_data={},bot_data={})
        await start.start(update,ctx)
        self.assertEqual(ctx.user_data['region'],'tashkent')
        self.assertIn('RED TAXI',msg.reply_text.await_args.args[0])
        self.assertEqual(msg.reply_text.await_count,1)

    async def test_brand_and_spectre_auto_outbox_and_retry(self):
        for kind in ('brand','spectre'):
            with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ,{'PERSIST_DIR':directory}):
                msg=N(text='01 a 123 bc', reply_text=AsyncMock())
                bot=N(send_message=AsyncMock(return_value=N(message_id=88)))
                ctx=N(bot=bot, bot_data={}, user_data={
                    '_application_kind':kind, '_application_region':'tashkent',
                    'b_name':'Test <name>', 'b_phone':'+998901234567',
                    'b_model':'Cobalt','b_year':'2022','b_color':'Oq'})
                update=N(message=msg,effective_message=msg,effective_user=N(id=9,username='test',full_name='Test'),effective_chat=N(type='private'))
                await brand.brand_get_plate(update,ctx)
                outbox=ctx.bot_data['brand_sheets_outbox']
                self.assertEqual(len(outbox),1)
                code,item=next(iter(outbox.items()))
                self.assertTrue(code.startswith('RD-'))
                self.assertEqual(item['payload']['fields']['plate'],'01A123BC')
                self.assertEqual(item['status'],'pending')
                self.assertEqual(ctx.bot_data['brand_reviews'][code]['status'],'approved')
                self.assertIsNone(bot.send_message.await_args.kwargs['reply_markup'])
                from bot.brand_sheets import flush
                with patch('bot.brand_sheets.configuration',return_value=('url','secret')), patch('bot.brand_sheets.post_export',new_callable=AsyncMock) as post:
                    await flush(ctx)
                    await flush(ctx)
                post.assert_awaited_once()
                self.assertEqual(outbox[code]['status'],'sent')
