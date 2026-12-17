import {test,expect} from '@playwright/test';
test('ask and inspect source',async({page})=>{
 await page.goto('http://127.0.0.1:8089');
 await page.getByLabel('Question').fill('What token role does Prometheus require?');
 await page.getByRole('button',{name:'Ask assistant'}).click();
 await expect(page.getByText('Monitoring access policy',{exact:false}).first()).toBeVisible();
 await expect(page.getByText('Prometheus metrics require a MONITOR role token.',{exact:false}).first()).toBeVisible();
});
test('ingest and retrieve',async({page})=>{
 await page.goto('http://127.0.0.1:8089');
 await page.getByLabel('id',{exact:true}).fill('browser-travel');
 await page.getByLabel('title',{exact:true}).fill('Browser travel policy');
 await page.getByLabel('text',{exact:true}).fill('Travel reimbursement ceiling is 42 credits.');
 await page.getByRole('button',{name:'Index document'}).click();
 await expect(page.getByText('Document indexed.')).toBeVisible();
 await page.getByLabel('Question').fill('Travel reimbursement ceiling');
 await page.getByRole('button',{name:'Ask assistant'}).click();
 await expect(page.getByText('Browser travel policy',{exact:false}).first()).toBeVisible();
});
