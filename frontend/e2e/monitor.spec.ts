import {test,expect} from "@playwright/test";
test("monitor renders live API counts and failure state on mobile",async({page})=>{
 await page.setViewportSize({width:360,height:800});
 await page.route("**/weather-api/monitor",route=>route.fulfill({json:{available:true,observations:[{station:"0200E",count:1804,start:"2022-01-01",end:"2026-12-09",missing_within_span:0}],forecasts:[{station:"0200E",count:8,latest_capture:"2026-12-13T03:44:00Z",first_valid_day:"2026-12-13",last_valid_day:"2026-12-20"}],shadow_predictions:0,backups:[],collector:{ok:false,finished_at:"2026-12-13T03:44:00Z",tasks:[{task:"pipeline",ok:false,error:"CalledProcessError"}]},checked_at:"2026-12-13T03:45:00Z"}}));
 await page.goto("/monitor");
 await expect(page.getByRole("heading",{name:"Collector monitor"})).toBeVisible();
 await expect(page.getByText("1,804",{exact:true})).toBeVisible();
 await expect(page.getByText("One or more tasks failed")).toBeVisible();
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBe(true);
});
