# Demonstration walkthrough

## Successful run (about 2 minutes)

1. Start the app and open **Evaluation criteria and weights**. Confirm the five active criteria total 100%.
2. Upload all four PDFs from `data/sample_proposals/`.
3. Keep the supplier names, set submission dates and experience ratings, and choose **Synthetic demo scores**.
4. Select **Evaluate suppliers**. Confirm a run ID is shown and the leaderboard ranks NexaWorks first, followed by Apex Systems, Orbit Digital, and BrightPath Tech.
5. Open a scorecard to review its evidence, criterion benchmark, gap, relative percentage, and justification. Download the JSON result.

## Validation/error case

1. Upload any non-PDF file renamed with a `.pdf` extension, or a scanned/image-only PDF with no extractable text.
2. Start evaluation in either mode. The document tool displays an extraction error, and the batch is stopped without saving partial supplier results.

An additional criteria validation case: change an active weight so the active total is not 100%. The app disables **Save criteria** and blocks evaluation until the active weights sum to 100%.
