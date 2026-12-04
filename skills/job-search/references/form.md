# Filling the form

Fill the application in the browser with the drafts he approved, working in the tab step 4 opened, and stop at Submit.

## Keep it cheap

Every page read stays in the conversation and is re-read on each later step. Find fields with `find` or `read_page` with the interactive filter, set them with `form_input` by reference, and take a screenshot only when a field won't show up any other way (a custom dropdown, a widget drawn on a canvas). Don't re-read a page you just filled to check it; read it once at the Submit stop.

## What gets filled

- **Plain facts** from `screening-answers.md` and `application-answers.md`: name, contact details, links, work history, work authorization, sponsorship, self-identification, how he heard about the job. Fill them without asking.
- **Approved answers**: the answers, salary, and knock-out answers he approved in step 5, exactly as approved.
- **Uploads**: the resume and cover letter files he approved (the PDFs, unless the site takes only DOCX), through the browser's upload tool (`file_upload` in Chrome), using the files' full paths. A browser with no upload tool, such as Claude Code's browser pane, leaves the upload to him: stop at it, give him each file's full path to attach there himself, and go on when he says it's attached. A site that parses the resume into fields (Workday, many Indeed forms) gets its parsed fields checked against the master resume: fix wrong titles, dates, and employers, and fill what it dropped.
- **Prefilled fields** (Indeed and LinkedIn fill from his profile): check each against `application-answers.md` and fix what's out of date.
- **Optional fields** the answer bank doesn't cover: leave blank and list them at the Submit stop.

## When to stop and ask

- **A written question that wasn't drafted**: stop filling. Draft an answer from the resume, run it through humanize, show it, and fill it on his OK.
- **A question that could screen him out** and wasn't in the review (degree, minimum years, on-site, relocation, a salary cap): stop and show the question with his true answer, even when the answer bank has it. Fill it on his OK.
- **A sign-in, code, CAPTCHA, or new account**: stop, as SKILL.md's rules say.
- **A field that won't take the text** (a limit hit, a format refused): fix it with a shorter version or the right format, and mention it at the Submit stop.

## Moving through the form

Click Next, Continue, or Save and continue to move between pages, and stop at the button that sends the application. On LinkedIn Easy Apply, untick "Follow <company>" on the last page, which LinkedIn leaves ticked.

## The Submit stop

On the page with the final Submit button, read the form once more (the review page, where the site has one) and give him the summary SKILL.md step 6 describes. Then wait: he clicks Submit, and tells you when it's sent.
