CREATE TABLE "usage_event" (
	"id" text PRIMARY KEY NOT NULL,
	"visit_id" text NOT NULL,
	"name" text NOT NULL,
	"region_id" text,
	"beat_id" text,
	"detail" text,
	"created_at" timestamp DEFAULT now() NOT NULL
);
--> statement-breakpoint
CREATE INDEX "usage_event_created_at_idx" ON "usage_event" USING btree ("created_at");