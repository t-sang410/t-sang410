<p align="center">
  <img src="./assets/banner.svg" width="100%" alt="Pixel-art banner: Adam coding on a laptop at night while rain falls on the city outside his window" />
</p>

<p align="center">
  <a href="https://adamtsang.dev"><img src="https://img.shields.io/badge/adamtsang.dev-2a2546?style=for-the-badge&logo=astro&logoColor=f2a65a" alt="Website" /></a>
  <a href="https://www.linkedin.com/in/adam-tsang-dev/"><img src="https://img.shields.io/badge/LinkedIn-2a2546?style=for-the-badge&logo=linkedin&logoColor=f2a65a" alt="LinkedIn" /></a>
</p>

### ☔ `whoami`

```text
> name ........ Adam Tsang
> based in .... Vancouver, BC  (from Hong Kong)
> studying .... BSc Computer Science, AI option @ UBC, 3rd year
> last job .... Software Engineering Intern @ StarryCraze Technology, HK (summer 2026)
> looking for . a 2027 co-op or internship (January, May or September start)
> into ........ AI agents · full-stack apps · machine learning
> off-screen .. football, and EA SPORTS FC since 2014
```

Most of what I build starts as something I wanted for myself: an agent that finds internships and tailors my applications, a camera app that coaches you while you shoot, and a tool that tries to break a trading strategy before you trust it. Last summer I made a media pipeline survive crashes and API outages and run 24/7 on a Google Cloud VM.

### 🧰 toolbox

<p align="center">
  <img src="https://skillicons.dev/icons?i=py,ts,js,java,c,cpp,react,nextjs,nodejs,fastapi&perline=10" alt="Python, TypeScript, JavaScript, Java, C, C++, React, Next.js, Node.js, FastAPI" /><br />
  <img src="https://skillicons.dev/icons?i=pytorch,sklearn,tailwind,sqlite,astro,gcp,aws,linux,git&perline=10" alt="PyTorch, scikit-learn, Tailwind CSS, SQLite, Astro, Google Cloud, AWS, Linux, Git" />
</p>

### 🛠️ things I've built

<table>
<tr>
<td width="50%" valign="top">

**[Claude Job Search](https://github.com/t-sang410/claude-job-search)**<br />
An internship search agent run by Claude Code. It pulls postings from 129 companies' Greenhouse, Lever and Ashby boards plus four GitHub lists into SQLite (4,000+ so far), filters out roles I can't take, then tailors a one-page resume and cover letter for each one I pick. It never submits anything for you.<br />
`Python` `Playwright` `SQLite` `Claude Code` · 248 tests

</td>
<td width="50%" valign="top">

**[StressLab](https://github.com/Gobl1nGang/StressLab)**<br />
Backtests retail trading strategies and tries to falsify them. I trained a PyTorch LSTM on 10-day return windows from 1,400+ NASDAQ tickers, which turns a pass/fail backtest into a failure-risk score, shown on a Next.js dashboard.<br />
`PyTorch` `FastAPI` `Next.js` `Recharts`

</td>
</tr>
<tr>
<td width="50%" valign="top">

**[PictureThis](https://github.com/Gobl1nGang/PictureThis)** · 6th at BizTech Kickstart<br />
A camera app that streams live frames to a vision model on AWS Bedrock and coaches you on composition and lighting as you shoot. It also has manual ISO, shutter and focus-peaking controls and a Skia photo editor.<br />
`React Native` `TypeScript` `AWS Bedrock`

</td>
<td width="50%" valign="top">

**[WrappedTs](https://github.com/Gobl1nGang/DAX)** · nwHacks<br />
Turns your Instagram data export into an animated 18-slide "wrapped" recap, with D3 force graphs.<br />
`FastAPI` `Next.js` `D3` `Anime.js`

</td>
</tr>
</table>

<sub>Also: [hk-job-tracker](https://github.com/t-sang410/hk-job-tracker), the JobsDB scraper Claude Job Search grew out of, and [my site](https://github.com/t-sang410/personal-site), an Astro build that looks like an old pixel desktop.</sub>

<p align="center"><sub>Banner drawn pixel by pixel in Python: <a href="./banner/make_banner.py">banner/make_banner.py</a></sub></p>
