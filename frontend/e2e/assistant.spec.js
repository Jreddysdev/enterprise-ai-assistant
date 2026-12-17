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

test('upload synthetic PDF and retrieve its content',async({page})=>{
 const stream='BT /F1 12 Tf 20 200 Td (Synthetic parking allowance is 17 credits.) Tj ET';
 const objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [3 0 R] /Count 1 >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 300] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>','<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>','<< /Length '+stream.length+' >>\nstream\n'+stream+'\nendstream'];
 let pdf='%PDF-1.4\n';const offsets=[0];
 objects.forEach((obj,i)=>{offsets.push(pdf.length);pdf+=(i+1)+' 0 obj\n'+obj+'\nendobj\n'});
 const xref=pdf.length;pdf+='xref\n0 6\n0000000000 65535 f \n'+offsets.slice(1).map(n=>String(n).padStart(10,'0')+' 00000 n \n').join('')+'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n'+xref+'\n%%EOF\n';
 await page.goto('http://127.0.0.1:8089');
 await page.getByLabel('PDF file (optional, maximum 2 MB)').setInputFiles({name:'synthetic.pdf',mimeType:'application/pdf',buffer:Buffer.from(pdf)});
 await page.getByLabel('id',{exact:true}).fill('browser-pdf');
 await page.getByLabel('title',{exact:true}).fill('Synthetic parking policy');
 await page.getByRole('button',{name:'Index document'}).click();
 await expect(page.getByText('Document indexed.')).toBeVisible();
 await page.getByLabel('Question').fill('Parking allowance');
 await page.getByRole('button',{name:'Ask assistant'}).click();
 await expect(page.getByText('Synthetic parking allowance is 17 credits.',{exact:false}).first()).toBeVisible();
});
