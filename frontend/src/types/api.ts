export type SpacecraftId = "voyager-1" | "voyager-2";

export type SpacecraftName = "Voyager 1" | "Voyager 2";

export type CacheStatus = "current" | "stale";

export interface SpacecraftState {
  epoch_utc: string;
  julian_date: number;
  x_km: number;
  y_km: number;
  z_km: number;
  vx_km_s: number;
  vy_km_s: number;
  vz_km_s: number;
  distance_from_sun_km: number;
  speed_relative_to_sun_km_s: number;
}

export interface SpacecraftResponse {
  spacecraft: SpacecraftName;
  source: "NASA/JPL Horizons";
  origin: "Sun";
  frame: "ICRF";
  time_scale: "UTC";
  position_unit: "km";
  velocity_unit: "km/s";
  correction: "geometric";
  earth_origin: "Earth center";
  earth_distance_km: number;
  one_way_light_time_seconds: number;
  round_trip_light_time_seconds: number;
  light_time_method: "geometric approximation";
  retrieved_at_utc: string;
  cache_status: CacheStatus;
  cache_expires_at_utc: string | null;
  state: SpacecraftState;
}

export interface UnavailableSpacecraft {
  spacecraft: SpacecraftName;
  detail: string;
}

export interface SpacecraftSummary {
  spacecraft: SpacecraftResponse[];
  unavailable: UnavailableSpacecraft[];
}

export interface VoyagerImage {
  nasa_id: string;
  title: string;
  description: string | null;
  date_created: string | null;
  center: string | null;
  credit: string | null;
  source_url: string;
  image_url: string;
  thumbnail_url: string | null;
}

export interface VoyagerImageResponse {
  spacecraft: string;
  source: string;
  page: number;
  page_size: number;
  total_hits: number;
  items: VoyagerImage[];
}

export interface MissionMilestone {
  spacecraft: SpacecraftName | "Both";
  date: string;
  title: string;
  description: string;
  source_url: string;
}

export interface TimelineResponse {
  source: "NASA Voyager Mission Timeline";
  items: MissionMilestone[];
}

export interface DetailErrorResponse {
  detail: string;
}
