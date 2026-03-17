import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { tap } from 'rxjs/operators';
import { environment } from '../../environments/environment';

@Injectable({
  providedIn: 'root',
})
export class Client {
  constructor(private http: HttpClient) {}

  /**
   * Perform admin login against backend `/auth/login`.
   * On success the token and user info are stored in sessionStorage.
   */
  login(payload: { username: string; password: string }): Observable<any> {
    return this.http.post<any>(environment.apiUrl + environment.AUTH_LOGIN_PATH, payload).pipe(
      tap((res) => {
        if (res && res.access_token) {
          sessionStorage.setItem('auth_token', res.access_token);
          sessionStorage.setItem('user', JSON.stringify(res.user));
        }
      })
    );
  }

  logout(): Observable<any> {
    return this.http.post<any>(environment.apiUrl + environment.AUTH_LOGOUT_PATH, {}).pipe(
      tap(() => {
        sessionStorage.removeItem('auth_token');
        sessionStorage.removeItem('user');
      })
    );
  }

  isLoggedIn(): boolean {
    return !!sessionStorage.getItem('auth_token');
  }

  isAdmin(): boolean {
    const user = sessionStorage.getItem('user');
    if (!user) return false;
    try {
      return JSON.parse(user).is_admin === true;
    } catch {
      return false;
    }
  }

  getUser(): any {
    const user = sessionStorage.getItem('user');
    return user ? JSON.parse(user) : null;
  }
}
