# Incident INC-0412: wrong hearing dates on notices

**Date:** 9 April 2026
**Severity:** SEV-2
**System:** Project Lantern

## Summary

A batch of 2,140 notices printed hearing dates one day earlier than the real date. Courts affected: Pune, Nagpur and Hubballi.

## Detection

An advocate at Hegde Legal in Hubballi saw that a notice did not match the court's cause list and called Kestrel. Legal Operations analyst Sana Pillai logged the incident at 11:20.

## Root cause

Orbit LMS exports hearing dates as midnight India time (IST). Lantern's date library read them as UTC, which moved every date back by one day.

## Fix

Neel Varghese patched the date parsing the same day. Corrected notices were re-sent on 11 April 2026.

## Approval

The batch was approved by an analyst. At the time no rule required senior sign-off for large batches.

## Follow-up

See the Legal Operations weekly meeting of 15 April 2026.
