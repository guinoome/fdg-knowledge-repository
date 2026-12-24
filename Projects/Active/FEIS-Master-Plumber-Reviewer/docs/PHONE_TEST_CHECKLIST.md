# Phone test checklist

This is a hands-on check on a real Android phone (Android 8 or newer). It takes about 45 minutes, plus a 5-minute wait in step 6. Each step says what to do and what you should see. Note any step where you see something else, with the step number, what you saw, and a screenshot if you're willing to share it. Then send me your notes together with your phone model and Android version (Settings → About phone).

Nothing here uses your accounts, contacts or files. The app keeps everything on the phone. It goes online only to look for new questions, new library content and a newer app version.

## 1. Install

1. Open the release page on the phone: **github.com/guinoome/fdg-knowledge-repository/releases**. Then open **Master Plumber Reviewer 0.3.0**.
2. Under **Assets**, tap `feis-mpr-0.3.0-vc4.apk`. If Chrome warns that the file may be harmful, choose **Download anyway**.
3. Open the download. Android asks whether to let Chrome install apps: tap **Settings**, switch on **Allow from this source**, then go back.
4. Tap **Install**. Google Play Protect may say it doesn't recognise the developer. Choose **More details → Install anyway** (or **Scan app**, then install).
5. ✅ You should see an app called **MP Reviewer**. It shows the version on its About screen: 0.3.0. If you already had an older version, it installs over it and your history is still there.

## 2. First start

1. Open the app with the phone **online**.
2. ✅ The **Dashboard** opens with two large cards: **HVAC & MEP Library** (22 titles) and **Master Plumber Reviewer** (123 questions or more). Tap **Master Plumber Reviewer**.
3. ✅ Its home screen shows "123 practice questions · pack v2 (preview)" (or higher). Below it is a notice that the questions are a preview and not yet reviewed by a licensed Master Plumber.
4. Scroll down. ✅ It says the app is not affiliated with the Professional Regulation Commission.
5. ✅ The home screen lists Live diagrams, Live exam, Study by topic, Mock and random exams, and History and progress. The back arrow returns to the Dashboard, where Settings and About are. In the steps below, "home screen" means the reviewer's own.

## 3. Study mode

1. Tap **Study by topic**, choose one topic, then tap **Start**.
2. ✅ The screen reads "Question 1 of …" with four options, A to D.
3. Pick an option and tap **Check answer**. ✅ You are told Correct or Incorrect, and the right answer is shown. Below that are the explanation and, for calculations, the given data, formula and steps. Then come why the other options are wrong, and the source.
4. Tap **Try this question again**. ✅ The question resets.
5. Tap the **star** to bookmark it, then **Report a problem**. Pick a reason and tap **Save report**. ✅ A message confirms it was saved on this phone.
6. Use **Next** and **Previous**. ✅ They move one question at a time.
7. Make the text bigger: phone **Settings → Display → Font size**, set to the largest, then return to the app. ✅ Nothing is cut off, and you can scroll to every button. Put the font size back afterwards.

## 4. Leave and come back

1. In the middle of a study session, press the phone's **Home** button. Then swipe the app away in the recent-apps view, so it is fully closed.
2. Open the app again and tap **Master Plumber Reviewer**. ✅ The home screen shows **Continue where you left off**. **Resume** opens the same question.

## 5. Timed exam

1. Go back to the home screen and tap **Mock and random exams**. Set **Questions** to 20 and **Minutes** to 30, then tap **Start random exam**.
2. ✅ A countdown shows near the top. Pick an option and tap **Check answer**. ✅ Your answer turns green or red at once, the right answer is shown, and the explanation follows, with the given data, formula and steps for calculations. A checked answer can no longer be changed. The timer keeps running while you read.
3. Answer about five questions, and leave one of them chosen but not checked. Tap **Flag for review** on another. ✅ The line at the top counts correct, wrong and not checked. Open the question list (the **All questions** button). ✅ Checked questions show a check mark or a cross, the unchecked one shows ●, and the flagged one shows F.
4. Note the time left. Press **Home**, wait 2 minutes, then reopen the app. ✅ The time left is about 2 minutes less: the clock kept running.
5. Swipe the app away, then open it again and **Resume** the exam. ✅ You return to the same place with the same answers, and the time is still correct.
6. Change the phone's clock: **Settings → System → Date & time**. Switch off automatic time and set the time one hour **later**. Go back to the app. ✅ The exam is **not** over. The time left has dropped only by the minute or so you spent in Settings, not by an hour. Switch automatic time back on.
7. Tap **Review and submit**, then **Submit exam**, and confirm with **Submit**. ✅ The results page shows:
   - your score
   - a pass or fail against the **practice pass mark** (labelled as a practice setting, not the official rule)
   - a **By topic** breakdown
   - a review where every question shows your answer, the right answer and the explanation
8. Try to change an answer in the review. ✅ You can't: submitted exams are locked.

## 6. Time running out

1. Start another random exam with **5 questions** and **5 minutes**. Answer one question, then put the phone down for 6 minutes (the screen may turn off).
2. Come back. ✅ The exam submitted itself at 00:00. Results are shown, and the unanswered questions count as wrong.

## 7. Offline

1. Turn on **Airplane mode**.
2. Do a few study questions and start and submit a short exam. ✅ Everything works.
3. Open **Settings** in the app and tap **Check for updates now**. ✅ It reports that the check failed (offline), and nothing else changes.
4. Turn Airplane mode off.

## 8. History and progress

1. Open **History and progress**. ✅ Your exams are listed with their scores. You'll see a score chart once you've done two or more exams, accuracy by topic, and a **Needs review** count for missed questions.
2. On the home screen, tap **Review missed questions**. ✅ It opens a study session made only of the questions you missed.

## 9. Look and feel

1. Turn the phone sideways. ✅ The layout still reads well, and you keep your place.
2. Switch the phone to **dark mode**, or choose Dark under **Theme** in the app's Settings. ✅ The text stays easy to read, and the right and wrong colours are still clear.
3. Use the back gesture during an exam. ✅ The app asks **Leave the exam?** before leaving, and the exam stays open to resume.
4. Optional: turn on **TalkBack**. Check that the options and buttons are read out sensibly. Turn TalkBack off afterwards.

## 10. Updates

1. In the app's **Settings**, look at **App version**. ✅ It says "Installed: 0.3.0 (build 4)".
2. Tap **Check for updates now**. ✅ The app says it is the newest version. Before the branch is merged into `main`, it also says that no questions and no library have been published yet. After the merge, it reports that both are up to date.
3. New **questions and library content** need nothing from you. After the merge, open the app once a day or so while online. ✅ The version numbers on the Dashboard go up by themselves. New questions usually come on Mondays.
4. A new **app version** needs one tap from you, because Android does not let an app outside a store replace itself. When there is one, the Dashboard says so. Tap **Update in Settings → Open the download page**, then download and install it. ✅ It installs **over** the old one, and your history and bookmarks are still there.

## 11. HVAC & MEP Library

1. On the Dashboard, tap **HVAC & MEP Library**. ✅ 22 titles are listed, with a notice that no licensed engineer has reviewed them yet.
2. Type **pump** in the search box. ✅ The list shortens. Clear it again.
3. Open **3. Duct Design and Sizing** and tap a section to open it. ✅ The text, tables and formulas are easy to read. The sources are at the end.
4. Tap the **Calculators** filter, open **12. Duct Pressure Loss and Sizing**, then **Size a duct**. Change **Airflow** to 1000. ✅ The answer changes to 500 mm as you type. Try a wrong value such as "1,5". ✅ The box says what is wrong.
5. Close the app fully and return to the same calculator. ✅ Your value is still there. **Start over** clears it.
6. Tap the **Templates** filter, open **20. RFI Register and Forms → RFI register**, and create a project. Add an RFI with a subject. ✅ The totals count it. Open it and tap **Share**. ✅ Your phone offers its apps to send the text.
7. In the project, open the ⋮ menu and choose **Save as a spreadsheet file**. ✅ The file opens in a spreadsheet app.
8. Open **19. Maintenance Checklists → Air handling unit** and start a check. Mark a line **Needs work** and add a note. Leave and come back. ✅ The marks and the note are kept.
9. **Compare one calculation with your own work or with a program you trust.** This is the most useful check you can do here. Note the title, the values you typed and both answers if they differ.

## 12. Live diagrams and live exam

1. In the reviewer, tap **Live diagrams → Height makes pressure**. Drag the round handle up and down. ✅ The tank follows your finger, the needle turns and the jet reaches farther. The page does not scroll while you drag.
2. Put a finger beside the handle and swipe. ✅ The page scrolls as usual.
3. Tap **Pause**. ✅ The water stops. Tap **Play** again.
4. Open **Why a trap needs a vent**. Choose **Blocked** and tap **Flush upstairs**. ✅ The water seal is sucked out and the text turns to a warning. **Refill the trap** puts it back.
5. Go back to the reviewer's home screen and tap **Live exam**. Choose **5 tasks** and **1 minute each**, then **Start**. ✅ Set the value by dragging or with the slider, or tap the letters on the house. **Check answer** marks it at once and shows the solution.
6. Press **Home** in the middle of a task, wait a minute and return. ✅ The clock waited for you.
7. Finish the exam. ✅ The score fills a tank, and every answer can be opened with its solution. **History and progress** lists it.
8. In **HVAC & MEP Library → Calculators**, open any calculator. ✅ It starts with a picture or a bar chart, and the sliders change the answer.
9. **Tell me if a drawing looks wrong to you as a plumber or engineer.** That is the most useful check here.

## Result

| Step | Result | Note |
|---|---|---|
| 1 Install | | |
| 2 First start | | |
| 3 Study mode | | |
| 4 Leave and come back | | |
| 5 Timed exam | | |
| 6 Time running out | | |
| 7 Offline | | |
| 8 History and progress | | |
| 9 Look and feel | | |
| 10 Updates | | |
| 11 HVAC & MEP Library | | |
| 12 Live diagrams and live exam | | |

Phone model and Android version:
