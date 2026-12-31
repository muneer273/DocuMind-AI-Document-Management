import { chromium } from '@playwright/test';
const browser=await chromium.launch({headless:true});
try {
 const page=await browser.newPage({viewport:{width:1440,height:1000}});
 await page.goto(process.env.BASE_URL||'http://localhost:5098');
 await page.getByRole('button',{name:'Manager',exact:true}).click();
 await page.getByRole('heading',{name:'Welcome, Alex'}).waitFor();
 await page.getByRole('button',{name:'How early should I request annual leave?'}).click();
 await page.getByText('14 calendar days',{exact:false}).first().waitFor();
 await page.getByRole('button',{name:'Documents',exact:true}).click();
 await page.getByRole('button',{name:'Upload document'}).click();
 await page.locator('input[type=file]').setInputFiles({name:'browser-demo.txt',mimeType:'text/plain',buffer:Buffer.from('The fictional browser smoke test code is Azure Rabbit.')});
 await page.getByRole('button',{name:'Upload and index'}).click();
 await page.getByRole('heading',{name:'browser-demo'}).waitFor();
 page.once('dialog',d=>d.accept());
 await page.getByRole('button',{name:'Delete',exact:true}).click();
 await page.getByText('Document deleted.').waitFor();
 console.log('Browser smoke passed');
} finally {await browser.close()}
