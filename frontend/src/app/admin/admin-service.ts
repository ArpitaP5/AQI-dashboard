import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

export interface CityDefault {
  id?: number;
  city_name: string;
  city_code: number;
  aqi_lag_24h: number;
  aqi_lag_168h: number;
  aqi_lag_8760h: number;
  aqi_lag_17520h: number;
  aqi_roll_mean_24h: number;
  aqi_roll_std_24h: number;
  aqi_roll_mean_168h: number;
  aqi_roll_std_168h: number;
  aqi_roll_mean_720h: number;
}

@Injectable({
  providedIn: 'root',
})
export class AdminService {
  private baseUrl = environment.apiUrl + environment.CITY_DEFAULTS_PATH;

  constructor(private http: HttpClient) {}

  /** Get all city defaults (public) */
  getAllCityDefaults(): Observable<CityDefault[]> {
    return this.http.get<CityDefault[]>(this.baseUrl);
  }

  /** Get defaults for a single city (public) */
  getCityDefault(cityName: string): Observable<CityDefault> {
    return this.http.get<CityDefault>(`${this.baseUrl}/${cityName}`);
  }

  /** Add a new city (admin only – token auto-attached by interceptor) */
  addCityDefault(city: CityDefault): Observable<CityDefault> {
    return this.http.post<CityDefault>(this.baseUrl, city);
  }

  /** Update an existing city (admin only) */
  updateCityDefault(cityName: string, city: Partial<CityDefault>): Observable<CityDefault> {
    return this.http.put<CityDefault>(`${this.baseUrl}/${cityName}`, city);
  }

  /** Delete a city (admin only) */
  deleteCityDefault(cityName: string): Observable<any> {
    return this.http.delete(`${this.baseUrl}/${cityName}`);
  }
}
