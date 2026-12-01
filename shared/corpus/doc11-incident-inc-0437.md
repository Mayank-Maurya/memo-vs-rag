# Incident INC-0437: records missing after migration dry run

**Date:** 19 August 2026
**Severity:** SEV-3
**System:** Project Tidewater, dry run 1

## Summary

318 loan records were missing from Harbor Core after the first dry run.

## Root cause

The Orbit LMS CSV export did not escape apostrophes in borrower names such as D'Souza and O'Brien, so those rows were cut off.

## Detection

A reconciliation check found that record counts did not match.

## Fix

Neel Varghese recognised the bug from a previous job and wrote a fixed exporter within two days. Production was not affected.

## Impact on plan

Cutover moved from 30 November 2026 to 15 January 2027 to allow an extra dry run.
