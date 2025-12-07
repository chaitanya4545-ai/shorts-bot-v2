# Release Checklist

Use this checklist before creating a GitHub release.

---

## Pre-Release Checklist

### Code Quality
- [ ] All `.env.example` has safe defaults
  - [ ] `DANGEROUS_AUTOMATION_I_UNDERSTAND=false`
  - [ ] `ENABLE_YOUTUBE_UPLOAD=false`
  - [ ] `ENABLE_S3_SYNC=false`
  - [ ] `YOUTUBE_PRIVACY=unlisted`
  - [ ] `MAX_UPLOADS_PER_HOUR=3`

- [ ] Tools tested locally
  - [ ] `tools/reddit_fetcher.py` downloads & logs permissions
  - [ ] `tools/approve_for_upload.py` moves files correctly
  - [ ] `benchmark/measure.py` runs without errors

- [ ] Documentation updated
  - [ ] README.md is concise (not marketing fluff)
  - [ ] docs/creator_mode.md has realistic workflow
  - [ ] docs/legal.md warns about copyright
  - [ ] docs/benchmarks.md has real numbers (not estimates)

### Testing

- [ ] Processed 10+ test videos successfully
- [ ] Ran benchmarks: `python benchmark/measure.py`
- [ ] Updated docs/benchmarks.md with actual results
- [ ] Tested permission workflow with 2-3 Reddit videos
- [ ] Verified metadata logging works
- [ ] Checked review → approve → upload flow

### Safety Verification

- [ ] DANGEROUS_AUTOMATION flag prevents accidental uploads
- [ ] Uploads default to "unlisted" privacy
- [ ] Rate limiting configured (MAX_UPLOADS_PER_HOUR)
- [ ] Permission tracking creates audit files
- [ ] No credentials in repository (.gitignore working)

### Documentation

- [ ] README.md links to docs/
- [ ] Creator Mode guide is practical (not theoretical)
- [ ] Legal guide is prominent and scary enough
- [ ] Benchmarks show real numbers from your hardware
- [ ] CHANGELOG.md updated with version changes

---

## Release Process

### 1. Version Bump

```bash
# Update version in files:
# - README.md (top line)
# - CHANGELOG.md (add new section)
# - docker-compose*.yml (image tags if applicable)
```

### 2. Final Testing

```bash
# Clean test
docker-compose down
docker volume prune -f
docker-compose -f docker-compose-realistic.yml build
docker-compose -f docker-compose-realistic.yml up -d

# Process test video
copy test.mp4 D:\shorts-factory\inbox\

# Verify output appears in review/
```

### 3. Commit & Tag

```bash
git add .
git commit -m "chore: prepare v2.1 release - safety & honesty improvements"
git tag -a v2.1.0 -m "v2.1: Safety locks, permission tracking, honest benchmarks"
git push origin main
git push origin v2.1.0
```

### 4. GitHub Release

Create release on GitHub:
- Tag: v2.1.0
- Title: "v2.1 - Safety & Honesty Release"
- Description:

```markdown
## What's New in v2.1

### 🛡️ Safety Improvements
- **DANGEROUS_AUTOMATION flag**: Double-confirm before enabling uploads
- **Permission tracking**: Reddit fetcher logs copyright permissions
- **Review workflow**: Manual approval before upload
- **Rate limiting**: Hard caps on uploads/day

### 📊 Honesty & Transparency  
- **Real benchmarks**: Script to measure YOUR hardware
- **Realistic claims**: No more "200 videos/hour" marketing
- **Creator Mode guide**: Practical daily workflow

### 🎯 What Changed
- README shortened (details moved to /docs/)
- All dangerous features OFF by default
- Permission proof required for Reddit content
- Benchmark script included

### ⚠️ Breaking Changes
- `.env` structure changed (review .env.example)
- New safety flag required for uploads
- Videos go to review/ instead of processed/

### 📚 Documentation
- [Creator Mode](docs/creator_mode.md) - Daily workflow
- [Legal Guide](docs/legal.md) - Copyright compliance
- [Benchmarks](docs/benchmarks.md) - Performance testing

---

**This release prioritizes safety and honesty over features.**

Read docs/legal.md before processing ANY content.
```

### 5. Post-Release

- [ ] Test cloning fresh repo
- [ ] Verify installation instructions work
- [ ] Update social media / Reddit posts
- [ ] Monitor GitHub issues for bug reports

---

## Version Numbering

- **Major (X.0.0)**: Breaking changes, major rewrites
- **Minor (x.X.0)**: New features, non-breaking
- **Patch (x.x.X)**: Bug fixes, documentation

Examples:
- v2.0.0 → Realistic optimization rewrite
- v2.1.0 → Safety features added
- v2.1.1 → Bug fix in reddit_fetcher.py

---

## Commit Message Format

```
type(scope): subject

Examples:
- feat(tools): add Reddit fetcher with permission logging
- fix(processor): correct review folder path
- docs(legal): add copyright strike warnings
- chore(release): prepare v2.1 release
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only
- `chore`: Maintenance, no code change
- `refactor`: Code change (no feature/fix)

---

## Post-Release Monitoring

### Week 1:
- [ ] Monitor GitHub issues
- [ ] Respond to installation questions
- [ ] Fix any critical bugs (patch release)

### Month 1:
- [ ] Collect user benchmarks
- [ ] Update docs/benchmarks.md with community results
- [ ] Plan v2.2 features based on feedback

---

**Remember**: Releases should be boring. If you're nervous, you forgot a checklist item. ✅
