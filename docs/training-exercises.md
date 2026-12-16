# FARM Task Lab exercises

The regular lab is the passing baseline. Branches under `training/` are
standalone snapshots intended for local exercises only. Each contains one
behavioral difference; the OpenAPI contract and the product requirements
still describe the expected behavior. Do not merge exercise branches into
`main` or deploy them.

1. Start the baseline and select a disposable database, such as
   `farm_training_alex`. Prepare its data using the README instructions.
2. Pick an exercise branch with the instructor. Fetch it and check it out
   in a separate worktree so your baseline checkout stays unchanged:

   ```bash
   git fetch origin
   git worktree add --detach ../farm-exercise origin/training/<exercise-name>
   ```

3. Stop the baseline server before using the same port. Start the API from
   the exercise worktree with a different disposable database name.
4. Write or run the same expectations against both versions. Record the
   request, expected behavior, and evidence from the exercise version.
   Use the shared requirements and Swagger rather than changing a test to
   accept the observed result.

Exercise commits skip GitHub Actions intentionally. Tests are unchanged
on those branches and can be run locally; the regular lab keeps its CI.
