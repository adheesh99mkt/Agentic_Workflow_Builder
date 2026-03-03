import { useState } from 'react';
import { useAuthStore } from '../lib/auth';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Input } from '../components/ui';
import { 
  User, 
  Mail, 
  Shield, 
  Building, 
  LogOut, 
  Edit3, 
  Save, 
  X,
  Key
} from 'lucide-react';

export function ProfileView() {
  const { user, logout } = useAuthStore();
  const [isEditing, setIsEditing] = useState(false);
  const [formData, setFormData] = useState({
    name: user?.name || '',
    email: user?.email || ''
  });

  const handleEdit = () => {
    setIsEditing(true);
    setFormData({
      name: user?.name || '',
      email: user?.email || ''
    });
  };

  const handleCancel = () => {
    setIsEditing(false);
    setFormData({
      name: user?.name || '',
      email: user?.email || ''
    });
  };

  const handleSave = () => {
    // In a real implementation, this would call an API to update the user
    console.log('Saving profile:', formData);
    setIsEditing(false);
    // For now, we'll just show an alert
    alert('Profile saved successfully!');
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleLogout = () => {
    if (confirm('Are you sure you want to logout?')) {
      logout();
    }
  };

  return (
    <div className="p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto space-y-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Profile Settings</h1>
          <p className="text-muted-foreground mt-2">
            Manage your personal information and account settings
          </p>
        </div>
        <div className="flex items-center gap-2">
          {isEditing ? (
            <>
              <Button variant="outline" onClick={handleCancel} className="gap-2">
                <X className="w-4 h-4" />
                Cancel
              </Button>
              <Button onClick={handleSave} className="gap-2">
                <Save className="w-4 h-4" />
                Save Changes
              </Button>
            </>
          ) : (
            <Button onClick={handleEdit} className="gap-2">
              <Edit3 className="w-4 h-4" />
              Edit Profile
            </Button>
          )}
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        {/* Personal Information Card */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <User className="w-5 h-5" />
              Personal Information
            </CardTitle>
            <CardDescription>
              Your basic account information
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <label htmlFor="name" className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70">
                Full Name
              </label>
              <Input
                id="name"
                name="name"
                value={formData.name}
                onChange={handleInputChange}
                disabled={!isEditing}
                placeholder="Enter your full name"
              />
            </div>
            
            <div className="space-y-2">
              <label htmlFor="email" className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70">
                Email Address
              </label>
              <Input
                id="email"
                name="email"
                type="email"
                value={formData.email}
                onChange={handleInputChange}
                disabled={!isEditing}
                placeholder="Enter your email address"
              />
            </div>

            <div className="border-t border-border my-4"></div>

            <div className="space-y-2">
              <label className="text-sm font-medium leading-none">
                Account ID
              </label>
              <div className="text-sm text-muted-foreground bg-muted p-2 rounded">
                {user?.id}
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Role and Permissions Card */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Shield className="w-5 h-5" />
              Role & Permissions
            </CardTitle>
            <CardDescription>
              Your current role and access level
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <label className="text-sm font-medium leading-none">
                Current Role
              </label>
              <div className="flex items-center gap-2 p-2 bg-primary/10 rounded">
                <Shield className="w-4 h-4 text-primary" />
                <span className="font-medium">
                  {user?.workspaceRole?.master_role_name || user?.roles?.[0] || 'N/A'}
                </span>
              </div>
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium leading-none">
                Workspace
              </label>
              <div className="flex items-center gap-2 p-2 bg-muted rounded">
                <Building className="w-4 h-4" />
                <span>
                  {user?.workspaceId ? `Workspace ID: ${user.workspaceId}` : 'No workspace assigned'}
                </span>
              </div>
            </div>

            <div className="border-t border-border my-4"></div>

            <div className="space-y-2">
              <label className="text-sm font-medium leading-none">
                Permissions
              </label>
              <div className="text-sm text-muted-foreground">
                {user?.menuItems?.length || 0} menu items accessible
              </div>
              <div className="text-xs text-muted-foreground">
                Based on your role: {user?.workspaceRole?.master_role_name || user?.roles?.[0] || 'N/A'}
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Account Actions Card */}
        <Card className="md:col-span-2">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Key className="w-5 h-5" />
              Account Actions
            </CardTitle>
            <CardDescription>
              Manage your account security and preferences
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex flex-col sm:flex-row gap-3">
              <Button 
                variant="outline" 
                className="flex-1 gap-2 justify-start"
                disabled
              >
                <Mail className="w-4 h-4" />
                Change Email Address
              </Button>
              
              <Button 
                variant="outline" 
                className="flex-1 gap-2 justify-start"
                disabled
              >
                <Key className="w-4 h-4" />
                Change Password
              </Button>
              
              <Button 
                variant="destructive" 
                className="flex-1 gap-2 justify-start"
                onClick={handleLogout}
              >
                <LogOut className="w-4 h-4" />
                Logout
              </Button>
            </div>
            
            <div className="text-sm text-muted-foreground p-3 bg-muted rounded">
              <strong>Note:</strong> Some account management features are coming soon. 
              For now, you can manage your profile information above.
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}